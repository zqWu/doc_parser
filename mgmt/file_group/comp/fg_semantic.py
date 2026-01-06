import json
from typing import List

from file_group.data_model import SemanticBlock, dataclass_list_to_str
from file_group.file_group_spec import FileGroupSpec


class FileGroupSemanticBlock:
    def __init__(self, fg: 'FileGroup'):
        self.fg = fg
        self.file_store = self.fg.file_store
        self.meta = self.fg.meta
        #
        self.semantic_block: List[SemanticBlock] = None

    def save_semantic_block(self, blocks: List[SemanticBlock]) -> None:
        self.semantic_block = blocks

        rel_path = FileGroupSpec.path_semantic_block
        self.file_store.save_file_str(self.meta.doc_id,
                                      rel_path,
                                      dataclass_list_to_str(self.semantic_block))

    def get_semantic_block(self) -> List[SemanticBlock]:
        if self.semantic_block is None:
            self._lazy_load_semantic_block()
        return self.semantic_block

    def _lazy_load_semantic_block(self):
        self.semantic_block = []
        rel_path = FileGroupSpec.path_semantic_block
        the_str = self.file_store.load_file_str(self.meta.doc_id, rel_path)
        if the_str:
            the_dict = json.loads(the_str)
            for _e in the_dict:
                self.semantic_block.append(SemanticBlock.deserialize_from_str_or_dict(_e))

    def save_doc_markdown(self, content: str) -> None:
        """保存md文件. """
        rel_path = FileGroupSpec.path_markdown
        self.file_store.save_file_str(self.meta.doc_id, rel_path, content)

    def get_doc_markdown(self) -> str:
        rel_path = FileGroupSpec.path_markdown
        return self.file_store.load_file_str(self.meta.doc_id, rel_path)

    def save_chunks(self, content: str):
        rel_path = FileGroupSpec.path_chunk
        self.file_store.save_file_str(self.meta.doc_id, rel_path, content)

    def get_chunks(self) -> str:
        rel_path = FileGroupSpec.path_chunk
        return self.file_store.load_file_str(self.meta.doc_id, rel_path)
