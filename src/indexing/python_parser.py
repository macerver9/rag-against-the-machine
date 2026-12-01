import ast
from src.indexing.chunk import PythonBlock


class PythonParser(ast.Nodevisitor):
    """Extract structural blocks from Python source code"""

    def __init__(self, content: str) -> None:
        self.content = content
        self.blocks: list[PythonBlock] = []
        self.line_offsets = self._get_line_offsets(content)
        self.class_depth = 0

    def _get_line_offsets(self, content: str) -> list[int]:
        """Get the starting character ofgfset of each line"""

        offsets = [0]

        for line in content.splitlines(keepends=True):
            offsets.append(offsets[-1] + len(line))

        return offsets

    def _get_offset(
        self,
        line_number: int,
        byte_column: int,
    ) -> int:
        """Convert AST line and bytte column in character offset."""