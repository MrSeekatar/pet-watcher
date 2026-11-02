" Object to store the motion options "
import configparser
import os

from logger import logger

class MotionStatus: # pylint: disable=R0902,R0903
    """ This class is used to store the motion status """
    def __init__(self):
        self.last_send_timestamp = None
        self.current_hour_out_of_range = False


class MotionOptions: # pylint: disable=R0902,R0903
    """ This class is used to store the motion options """
    def __init__(self, motion_config: dict):
        if motion_config is None:
            return

        # optional fields
        self.threshold = motion_config.getint('threshold', 25)
        self.min_area = motion_config.getint('min_area',500)
        self.image_save_dir = motion_config.get('image_save_dir', 'motion_images')
        self.has_display = os.environ.get("DISPLAY") is not None
        self.image_delay_seconds = motion_config.getfloat('image_delay_seconds', 1.0)
        self.time_limit_minutes = motion_config.getint('time_limit_minutes', 2)
        self.max_hour = motion_config.getint('max_hour', 21)
        self.min_hour = motion_config.getint('min_hour', 8)
        self.command_polling_minutes = int(motion_config.get('command_polling_minutes', 5))

    @staticmethod
    def get_motion_options():
        """
        Get the motion options from the configuration file

        """
        motion_config = configparser.ConfigParser()
        motion_config.read('motion.ini')
        motion = motion_config['motion']
        if motion is None:
            logger.error('Motion configuration not found in motion.ini')
            return None

        ret = MotionOptions(motion)
        logger.info('Motion settings:')
        logger.info('  Threshold      : %s', ret.threshold)
        logger.info('  Min Area       : %s', ret.min_area)
        logger.info('  Image Save Dir : %s', ret.image_save_dir)
        logger.info('  Has Display    : %s', ret.has_display)
        logger.info('  Image Delay    : %ds', ret.image_delay_seconds)
        logger.info('  Time Limit     : %dm', ret.time_limit_minutes)
        logger.info('  Min Hour       : %d', ret.min_hour)
        logger.info('  Max Hour       : %d', ret.max_hour)
        logger.info('  Command Polling: %dm', ret.command_polling_minutes)

        return ret
