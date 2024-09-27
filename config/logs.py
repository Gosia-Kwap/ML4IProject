import logging
import os
class Logs:
    def __init__(self):
        pass

    def load_logs(self, info_str: str = None , debug_str: str = None) -> None:
        # weather -> only once
        # pollution every station iterates
        cwd = os.getcwd()
        log_dir = os.path.join(cwd, "logs/")
        
        log_file = os.path.join(log_dir, "loading_data.log")
        logging.basicConfig(
            level=logging.INFO,
            format="%(asctime)s %(levelname)s %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
            filename=log_file,
        )
        if info_str is not None:
            logging.info(info_str)

        if debug_str is not None:
            logging.debug(debug_str)
        