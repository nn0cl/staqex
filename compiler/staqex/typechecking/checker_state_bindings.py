from __future__ import annotations

from .checker_operator_bindings import _check_operator_binding
from .checker_typed_bindings import _check_typed_binding
from ..ast_nodes import Call, EvolveExpr, BraLit, KetLit, TupleExpr
from ..dimensions import split_product_payload
from .context import Ty

def _check_state_binding(self, stmt, enum_names, struct_names, class_meta, scope_declarations):
    self._check_duplicate_declarations(
        stmt.names, stmt.span, scope_declarations, stmt.expr
    )
    if stmt.ty is not None:
        self._validate_local_dimension_surface(
            stmt.ty, stmt.span.line, stmt.span.col
        )
    if self._try_desugar_omitted_bind(stmt):
        return

    if isinstance(stmt.expr, EvolveExpr):
        seed_tys = []
        for name, seed in zip(stmt.names, stmt.expr.seeds):
            st = self._infer(seed)
            self.env[name] = st
            seed_tys.append(st)
        inferred = self._infer(stmt.expr)
        # Pairwise dim match for tuple evolve results
        if (
            isinstance(stmt.expr.body, type(None)) is False
            and stmt.expr.body is not None
            and isinstance(stmt.expr.body.result, TupleExpr)
            and len(stmt.names) == len(stmt.expr.body.result.items)
        ):
            for i, (name, item) in enumerate(
                zip(stmt.names, stmt.expr.body.result.items)
            ):
                item_ty = self.typed.get(id(item)) or self._infer(item)
                if i < len(seed_tys):
                    seed_ty = seed_tys[i]
                    if not seed_ty.dim.matches(item_ty.dim):
                        self._dim_error(
                            stmt.span.line,
                            stmt.span.col,
                            seed_ty.dim,
                            item_ty.dim,
                            "evolve-result",
                        )
                    self.env[name] = Ty(
                        "State", item_ty.payload, item_ty.dim
                    )
                    self._assert_is_state(
                        self.env[name], stmt.span.line, stmt.span.col, name
                    )
            return
        if stmt.ty is not None:
            declared = self._ty_from_ref(stmt.ty)
            self._check_assign(
                declared, inferred, stmt.span.line, stmt.span.col
            )
            # LISS-0418: bare `State x = evolve …` (no `<T>`)
            # must not mask `inferred`'s real kind (e.g.
            # Continuous on an invalid seed) behind the
            # declared placeholder -- see the identical fix a
            # few lines below in the general single-name path.
            ty = inferred if declared.payload == "Any" else declared
        else:
            ty = inferred
        for n in stmt.names:
            self.env[n] = ty
            self._assert_is_state(ty, stmt.span.line, stmt.span.col, n)
        return

    if len(stmt.names) > 1 and self._bind_product_components(stmt):
        return

    if _check_operator_binding(self, stmt):
        return
    if _check_typed_binding(self, stmt, enum_names, struct_names, class_meta):
        return

    inferred = self._infer(stmt.expr)
    if stmt.ty is not None:
        # ADR 0115: only `state name: T = …` (not Type-First) requires State.
        if stmt.via_state_keyword and stmt.ty.name != "State":
            self.diagnostics.append(
                {
                    "code": "STATE_ANNOTATION_TYPE_ERROR",
                    "line": stmt.span.line,
                    "col": stmt.span.col,
                    "message": (
                        "`state name: …` annotations require a `State<…>` "
                        f"carrier, got `{stmt.ty.name}`"
                    ),
                }
            )
            for n in stmt.names:
                self.env[n] = inferred
                self._assert_is_state(
                    inferred, stmt.span.line, stmt.span.col, n
                )
            return
        declared = self._ty_from_ref(stmt.ty)
        if (
            declared.kind == "Operator"
            and isinstance(stmt.expr, Call)
            and self._is_qft_call(stmt.expr)
        ):
            self._check_qft_call(stmt.expr, stmt.span.line, stmt.span.col)
        # Single name must not declare a product carrier (needs tuple bind)
        if (
            split_product_payload(declared.payload) is not None
            and len(stmt.names) == 1
        ):
            self.diagnostics.append(
                {
                    "code": "PRODUCT_BIND_ERROR",
                    "line": stmt.span.line,
                    "col": stmt.span.col,
                    "message": (
                        f"product type {declared} requires tuple bind "
                        f"`State<(…)> (a, b) = …`, not a single name"
                    ),
                }
            )
        self._check_ket_bra_local_dimension(
            stmt.ty, stmt.expr, stmt.span.line, stmt.span.col
        )
        self._check_assign(declared, inferred, stmt.span.line, stmt.span.col)
        # LISS-0203: a basis-label ket/bra literal is local-dimension
        # polymorphic — `|0>` is the zeroth basis state of whatever
        # space the declaration names, so it infers `Qubit` but is
        # legal in `State<Qutrit>` / `State<Qudit<D>>`. The label is
        # already validated against D by
        # `_check_ket_bra_local_dimension` just above; comparing
        # payload names as well rejects what that check accepted.
        # Non-literal values (e.g. `coin()`) still go through the
        # payload check, so no silent qubit embedding is introduced.
        if not isinstance(stmt.expr, (KetLit, BraLit)):
            self._check_payload_assign(
                declared, inferred, stmt.span.line, stmt.span.col
            )
        # LISS-0418: bare `State x = e` (Type-First, no `<T>`)
        # declares no more specific information than full
        # inference already provides -- storing the coarse
        # `Ty("State", "Any", ...)` here instead of `inferred`
        # was losing precise info (e.g. a Partial's own arity)
        # that a later use of `x` needs, a gap that went
        # unexercised before lowercase `state` (always
        # `inferred`-preserving) was retired in its favor.
        if declared.payload == "Any" and declared.kind == "State":
            ty = inferred
        # ADR 0154: preserve known unit suffix through Type-First binds.
        elif inferred.unit is not None:
            ty = Ty(
                declared.kind,
                declared.payload,
                declared.dim,
                unit=inferred.unit,
            )
        else:
            ty = declared
    else:
        ty = inferred
        # ADR 0180 / LISS-0290: desugar omitted ty from unique elaboration.
        if stmt.ty is None and not stmt.via_state_keyword:
            filled = self._type_ref_from_ty(ty)
            if filled is not None:
                self._fill_bind_ty(stmt, filled)
    for n in stmt.names:
        self.env[n] = ty
        if ty.kind == "Classical" and len(stmt.names) == 1:
            static_val = self._static_scalar_value(stmt.expr)
            if static_val is not None:
                self.static_scalars[n] = static_val
        # ADR 0180: inferred classical/Operator/object binds are not State.
        # `state` keyword and State-kind still require NLTS discipline.
        # LISS-0418: a bare `State x = e` declaration (Type-First,
        # no `<T>`) must also require NLTS discipline even though
        # `ty` now stores the precise `inferred` kind (which may
        # legitimately be non-"State", e.g. Continuous on a bad
        # seed) -- gating on `ty.kind == "State"` alone would skip
        # `_assert_is_state` (and its TYPE_NOT_STATE diagnostic)
        # exactly when it is most needed.
        bare_state_decl = (
            stmt.ty is not None
            and stmt.ty.name == "State"
            and not stmt.ty.args
        )
        if stmt.via_state_keyword or bare_state_decl or ty.kind == "State":
            self._assert_is_state(ty, stmt.span.line, stmt.span.col, n)
