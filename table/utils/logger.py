import logging
import sys

logging.basicConfig(
    level=logging.ERROR,
    stream=sys.stdout,
    # format='%(levelname)s - %(name)s - %(asctime)s - %(message)s',
    format='[%(asctime)s] %(name)s %(levelname)s: %(message)s',
    # datefmt='%Y-%m-%d %H:%M:%S',
    datefmt="%Y/%m/%d %H:%M:%S"
)

turn_off_debug = [

]

for _name in turn_off_debug:
    _log = logging.getLogger(_name)
    _log.setLevel(logging.INFO)


def get_logger(name):
    log = logging.getLogger(name)
    if name not in turn_off_debug:
        log.setLevel(logging.DEBUG)
    return log

# from logger import get_logger
# logger = get_logger(__name__)
