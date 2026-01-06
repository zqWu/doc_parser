from .data_model import ComponentAPI

from .figure.figure_api import FigureAPI
from .formula.formula_api import FormulaAPI
from .ocr.ocr_api import OcrAPI
from .table.table_api import TableAPI
from .layout.layout_api import LayoutAPI


def api_alive() -> dict:
    """检测各个 api接口是否 alive """
    apis = [
        FigureAPI(),
        FormulaAPI(),
        OcrAPI(),
        TableAPI(),
        LayoutAPI(),
    ]

    api_status = {}
    for api in apis:
        clazz_name = api.__class__.__name__
        api_status[clazz_name] = api.ruok()
    return api_status
