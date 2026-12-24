"""Optional syntactic screen for direct decimal limits. No label changes."""

from collections import Counter
from src.experiments.critique25 import cohort, unresolved, REPORT, require, PRIVATE, write


def walk(node):
    yield node
    for part in node.named_children:
        yield from walk(part)


def decimal(node):
    if node and node.type == "number_literal" and node.text.isdigit():
        return int(node.text)
    return None


def inspect(root):
    """Record only syntactic co-occurrence. Do not assume symbol resolution."""
    flags = set()
    if root.has_error:
        return {"parse_error"}
    for node in walk(root):
        if node.type == "array_declarator":
            size = node.child_by_field_name("size")
            fixed = decimal(size)
            if fixed is not None:
                flags.add("decimal_array")
                if fixed < 10000:
                    flags.add("decimal_below_10000")
            elif size:
                flags.add("symbol_or_expression")
        if node.type not in ("for_statement", "while_statement", "do_statement"):
            continue
        cond = node.child_by_field_name("condition")
        body = node.child_by_field_name("body")
        if cond is None or body is None:
            continue
        for cmp in walk(cond):
            if cmp.type != "binary_expression":
                continue
            op = cmp.child_by_field_name("operator")
            if not op or op.text not in (b"<", b"<=", b">", b">="):
                continue
            left, right = [cmp.child_by_field_name(s) for s in ("left", "right")]
            if op.text in (b">", b">="):
                left, right = right, left
            if left.type != "identifier" or decimal(right) is None:
                continue
            flags.add("loop_decimal_upper")
            for sub in walk(body):
                if sub.type != "subscript_expression":
                    continue
                idx = sub.child_by_field_name("indices")
                if idx and any(n.type == "identifier" and n.text == left.text for n in walk(idx)):
                    flags.add("loop_decimal_upper_with_subscript")
                    parent = sub.parent
                    if (
                        parent.type == "assignment_expression"
                        and parent.child_by_field_name("left") == sub
                    ) or (
                        parent.type == "binary_expression"
                        and parent.child_by_field_name("operator").text == b">>"
                        and parent.child_by_field_name("right") == sub
                    ):
                        flags.add("possible_direct_write")
    return flags


def run():
    from tree_sitter import Language, Parser
    import tree_sitter_cpp

    require(not PRIVATE, "Development only")
    parser = Parser(Language(tree_sitter_cpp.language()))

    def probe(src):
        return inspect(parser.parse(src.encode()).root_node)

    direct = "int main(){int a[1000];for(int i=0;i<1000;++i)a[i]=i;}"
    symbolic = "int main(){int n=50; int a[20];for(int i=0;i<n;++i)a[i]=i;}"
    require(
        "possible_direct_write" in probe(direct) and "possible_direct_write" not in probe(symbolic),
        "Unexpected control",
    )
    group = unresolved(*cohort())
    require(len(group) == 12, "Changed cohort")
    totals = Counter(flag for src in group.values() for flag in probe(src))
    keys = (
        "parse_error",
        "decimal_array",
        "decimal_below_10000",
        "symbol_or_expression",
        "loop_decimal_upper",
        "loop_decimal_upper_with_subscript",
        "possible_direct_write",
    )
    result = {"n": len(group), "programs": {k: totals[k] for k in keys}}
    write(REPORT.with_name("index25.json"), result)
    print(result)


if __name__ == "__main__":
    run()
