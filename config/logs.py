import logging
import os
class Logs:
    def __init__(self):
        pass

    def load_logs(self, info_str: str = None , debug_str: str = None) -> None:
        """
        Sets up the logging configuration and logs the given info and debug strings.

        Parameters
        ----------
        info_str : str, optional
            The string to log at the INFO level. Default is None.
        debug_str : str, optional
            The string to log at the DEBUG level. Default is None.

        Notes
        -----
        The log file is created in the "logs" directory in the current working
        directory. The log file is named "loading_data.log".
        """
        cwd = os.getcwd()
        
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
        