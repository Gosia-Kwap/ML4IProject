import logging
import os
class Logs:
    def __init__(self):
        pass

    def load_logs(self, info_str: str = None , debug_str: str = None) -> None:
        # weather -> only once
        # pollution every station iterates
        cwd = os.getcwd()
        #root = os.path.dirname(os.path.dirname(cwd))
        #root = (os.path.dirname(cwd)) # when running it from deployment
        
        log_file = os.path.join(cwd, "logs", "loading_data.log")

        logging.basicConfig(
            level=logging.INFO,
            format="%(asctime)s %(levelname)s %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
            filename=log_file,
            filemode="w"
        )
        if info_str is not None:
            logging.info(info_str)

        if debug_str is not None:
            logging.debug(debug_str)
        