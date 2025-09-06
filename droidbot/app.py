import logging
import os
import hashlib
from .intent import Intent


class App(object):
    """
    this class describes an app
    """

    def __init__(self, app_path, output_dir=None):
        """
        create an App instance
        :param app_path: local file path of app or package name for system apps
        :return:
        """
        assert app_path is not None
        self.logger = logging.getLogger(self.__class__.__name__)

        self.app_path = app_path

        self.output_dir = output_dir
        if output_dir is not None:
            if not os.path.isdir(output_dir):
                os.makedirs(output_dir)

        # Check if app_path is a package name (no path separators and no .apk extension)
        if not os.path.exists(app_path) and '/' not in app_path and not app_path.endswith('.apk'):
            # This is likely a package name for a system app
            self.package_name = app_path
            self.app_name = app_path.split('.')[-1].capitalize()
            self.main_activity = None  # Will be determined at runtime
            self.permissions = []
            self.activities = []
            self.apk = None
        else:
            # This is an APK file
            from androguard.core.apk import APK
            self.apk = APK(self.app_path)
            self.package_name = self.apk.get_package()
            self.app_name = self.apk.get_app_name()
            self.main_activity = self.apk.get_main_activity()
            self.permissions = self.apk.get_permissions()
            self.activities = self.apk.get_activities()
        
        self.possible_broadcasts = self.get_possible_broadcasts()
        self.dumpsys_main_activity = None
        self.hashes = self.get_hashes()

    def get_package_name(self):
        """
        get package name of current app
        :return:
        """
        return self.package_name

    def get_main_activity(self):
        """
        get package name of current app
        :return:
        """
        if self.main_activity is not None:
            return self.main_activity
        else:
            self.logger.warning("Cannot get main activity from manifest. Using dumpsys result instead.")
            return self.dumpsys_main_activity

    def get_start_intent(self):
        """
        get an intent to start the app
        :return: Intent
        """
        package_name = self.get_package_name()
        main_activity = self.get_main_activity()
        if main_activity:
            # Check if main_activity already includes package name
            if main_activity.startswith(package_name):
                # Remove the package name prefix to avoid duplication
                main_activity = main_activity[len(package_name):]
            package_name += "/%s" % main_activity
        return Intent(suffix=package_name)

    def get_start_with_profiling_intent(self, trace_file, sampling=None):
        """
        get an intent to start the app with profiling
        :return: Intent
        """
        package_name = self.get_package_name()
        main_activity = self.get_main_activity()
        if main_activity:
            # Check if main_activity already includes package name
            if main_activity.startswith(package_name):
                # Remove the package name prefix to avoid duplication
                main_activity = main_activity[len(package_name):]
            package_name += "/%s" % main_activity
        if sampling is not None:
            return Intent(prefix="start --start-profiler %s --sampling %d" % (trace_file, sampling), suffix=package_name)
        else:
            return Intent(prefix="start --start-profiler %s" % trace_file, suffix=package_name)

    def get_stop_intent(self):
        """
        get an intent to stop the app
        :return: Intent
        """
        package_name = self.get_package_name()
        return Intent(prefix="force-stop", suffix=package_name)

    def get_possible_broadcasts(self):
        possible_broadcasts = set()
        if self.apk:
            for receiver in self.apk.get_receivers():
                intent_filters = self.apk.get_intent_filters('receiver', receiver)
                actions = intent_filters['action'] if 'action' in intent_filters else []
                categories = intent_filters['category'] if 'category' in intent_filters else []
                categories.append(None)
                for action in actions:
                    for category in categories:
                        intent = Intent(prefix='broadcast', action=action, category=category)
                    possible_broadcasts.add(intent)
        return possible_broadcasts

    def get_hashes(self, block_size=2 ** 8):
        """
        Calculate MD5,SHA-1, SHA-256
        hashes of APK input file
        @param block_size:
        """
        if not self.apk or not os.path.exists(self.app_path):
            return {}
        
        md5 = hashlib.md5()
        sha1 = hashlib.sha1()
        sha256 = hashlib.sha256()
        f = open(self.app_path, 'rb')
        while True:
            data = f.read(block_size)
            if not data:
                break
            md5.update(data)
            sha1.update(data)
            sha256.update(data)
        return [md5.hexdigest(), sha1.hexdigest(), sha256.hexdigest()]
