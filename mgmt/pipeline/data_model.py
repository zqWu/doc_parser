from enum import Enum


class BboxLabel(str, Enum):
    Caption: str = 'Caption'  # 表格/图像/图表 等附带说明文本
    Footnote: str = 'Footnote'  # 脚注
    Formula: str = 'Formula'  # 公式
    ListItem: str = 'List-item'  # 列表, 多个类型的文本条目
    PageFooter: str = 'Page-footer'  # 页脚
    PageHeader: str = 'Page-header'  # 页眉
    Picture: str = 'Picture'  # 图片
    SectionHeader: str = 'Section-header'  # 小节header
    Table: str = 'Table'  # 表格
    Text: str = 'Text'  # 普通文本
    Title: str = 'Title'  # 标题

    def __str__(self):
        return f'{type(self).__name__}: {self.name}.{self.value}'

    @staticmethod
    def text_related_labels():
        """广义文本标签"""
        return [
            BboxLabel.Caption.value,
            BboxLabel.Footnote.value,
            BboxLabel.ListItem.value,
            BboxLabel.PageFooter.value,
            BboxLabel.PageHeader.value,
            BboxLabel.SectionHeader.value,
            BboxLabel.Text.value,
            BboxLabel.Title.value,
        ]
