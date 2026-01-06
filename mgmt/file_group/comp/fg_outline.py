import json
from typing import List, Optional

from file_group.data_model import dataclass_list_to_str, OutlineInfo
from file_group.file_group_spec import FileGroupSpec


class FileGroupOutline:
    def __init__(self, fg: 'FileGroup'):
        self.fg = fg
        self.file_store = self.fg.file_store
        self.meta = self.fg.meta
        #
        self.outline_info: Optional[List[OutlineInfo]] = None

    def set_outline(self, outline_list: List[OutlineInfo]) -> None:
        self.outline_info = outline_list

        rel_path = FileGroupSpec.path_outline
        self.file_store.save_file_str(self.meta.doc_id,
                                      rel_path,
                                      dataclass_list_to_str(self.outline_info))

    def get_outline(self) -> List[OutlineInfo]:
        if self.outline_info is None:
            self._lazy_load_outline_info()
        return self.outline_info

    def _lazy_load_outline_info(self) -> None:
        self.outline_info = []
        rel_path = FileGroupSpec.path_outline
        the_str = self.file_store.load_file_str(self.meta.doc_id, rel_path)
        if not the_str:
            return
        the_dict = json.loads(the_str)
        for _e in the_dict:
            self.outline_info.append(OutlineInfo.deserialize_from_str_or_dict(_e))
