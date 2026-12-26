"""Reproducible decisions with small, inspectable datasets and no third-party packages."""


def case(slug, title, topic, summary, lessons, question, context, method, rule, code,
         unit, rows, result, decision, caution, change, answer, source):
    """A named numeric row is both a console result and one bar in the page chart."""
    report = '\n\nfor label, value in rows:\n    print(f"{label}\\t{value:.10g}")\n'
    return dict(slug=slug, title=title, topic=topic, summary=summary, lessons=lessons,
                question=question, context=context, method=method, rule=rule,
                code=code.strip() + report, unit=unit, rows=rows, result=result,
                decision=decision, caution=caution, change=change, answer=answer, source=source)
