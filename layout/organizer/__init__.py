from .processor_hub import process_instances
from .page_element_viewer import view_layout_from_bytes

"""
organizer负责 将 instance(见 predictor)解析成
树状结构 LayoutTree (见 data_models.py)

class LayoutTree:
    header: Optional[TreeNode]
    content: Optional[List[TreeNode]]
    footer: Optional[TreeNode]
"""