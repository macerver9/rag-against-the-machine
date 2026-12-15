import ast

from src.indexing.chunk import PythonBlock


class PythonParser(ast.NodeVisitor):
    """Extract structural blocks from Python source code."""

    def __init__(self, content: str) -> None:
        self.content = content
        self.lines = content.splitlines(keepends=True)
        self.blocks: list[PythonBlock] = []
        self.line_offsets = self._get_line_offsets()
        self.class_depth = 0
        self.function_depth = 0

    def _get_line_offsets(self) -> list[int]:
        """Get the starting character offset of each line."""
        offsets = [0]

        for line in self.lines:
            offsets.append(offsets[-1] + len(line))

        return offsets

    def _get_offset(
        self,
        line_number: int,
        byte_column: int,
    ) -> int:
        """Convert AST position into character offset."""
        line_start = self.line_offsets[line_number - 1]
        line = self.lines[line_number - 1]

        character_column = len(
            line.encode("utf-8")[:byte_column].decode("utf-8")
        )

        return line_start + character_column

    def _add_block(
        self,
        node: ast.ClassDef | ast.FunctionDef | ast.AsyncFunctionDef,
        block_type: str,
    ) -> None:
        """Create a block from an AST node."""
        start_line = min(
            [node.lineno]
            + [decorator.lineno for decorator in node.decorator_list]
        )

        start = self.line_offsets[start_line - 1]

        if node.end_lineno is None or node.end_col_offset is None:
            raise ValueError("AST node has no ending position")

        end = self._get_offset(
            node.end_lineno,
            node.end_col_offset,
        )

        self.blocks.append(
            PythonBlock(
                type=block_type,
                name=node.name,
                start=start,
                end=end,
            )
        )

    def visit_ClassDef(self, node: ast.ClassDef) -> None:
        self._add_block(node, "class")

        self.class_depth += 1
        self.generic_visit(node)
        self.class_depth -= 1

    def visit_FunctionDef(
        self,
        node: ast.FunctionDef,
    ) -> None:
        block_type = (
            "method"
            if self.class_depth > 0 and self.function_depth == 0
            else "function"
        )

        self._add_block(node, block_type)

        self.function_depth += 1
        self.generic_visit(node)
        self.function_depth -= 1

    def visit_AsyncFunctionDef(
        self,
        node: ast.AsyncFunctionDef,
    ) -> None:
        block_type = (
            "method"
            if self.class_depth > 0 and self.function_depth == 0
            else "function"
        )

        self._add_block(node, block_type)

        self.function_depth += 1
        self.generic_visit(node)
        self.function_depth -= 1


def parse_python(content: str) -> list[PythonBlock]:
    """Parse Python content into structural blocks."""
    tree = ast.parse(content)

    parser = PythonParser(content)
    parser.visit(tree)

    return sorted(
        parser.blocks,
        key=lambda block: block.start,
    )
