"""Rule engine. The first functions are pure (no DB) so they are easy to test."""

PRIORITY_WEIGHTS = {3: 3, 2: 2, 1: 1}  # essential, recommended, optional


def requirement_applies(conditions, selected):
    """conditions: {question_id: {allowed choice ids}}; selected: {question_id: choice_id}.

    Answers of different questions are combined with AND, choices of the same
    question with OR. A requirement without conditions always applies.
    """
    for question_id, allowed in conditions.items():
        if selected.get(question_id) not in allowed:
            return False
    return True


def weighted_progress(rows):
    """rows: iterable of (priority, is_ready). Returns an int percentage 0..100."""
    total = done = 0
    for priority, ready in rows:
        weight = PRIORITY_WEIGHTS.get(priority, 1)
        total += weight
        if ready:
            done += weight
    if not total:
        return 0
    return int(round(100 * done / total))


def resolve_requirements(variant, selected):
    """Requirements of `variant` that apply to the user's answers."""
    reqs = variant.requirements.select_related("document").prefetch_related("conditions")
    result = []
    for req in reqs:
        conditions = {}
        for choice in req.conditions.all():
            conditions.setdefault(choice.question_id, set()).add(choice.id)
        if requirement_applies(conditions, selected):
            result.append(req)
    return result


def applicable_questions(procedure, variant):
    """Questions asked for this variant (questions with no variants apply to all)."""
    out = []
    for q in procedure.questions.prefetch_related("choices", "variants"):
        ids = {v.id for v in q.variants.all()}
        if not ids or variant.id in ids:
            out.append(q)
    return out


def prerequisite_chain(procedure):
    """All procedures to do before `procedure`, deepest first, cycle-safe."""
    ordered, seen = [], {procedure.pk}

    def visit(proc):
        for pre in proc.prerequisites.all():
            if pre.pk in seen:
                continue
            seen.add(pre.pk)
            visit(pre)
            ordered.append(pre)

    visit(procedure)
    return ordered
