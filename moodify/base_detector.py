from abc import ABC, abstractmethod


class BaseDetector(ABC):
    """
    מחלקת בסיס המגדירה ממשק לכל סוגי הגלאים.
    כאן מתקיימת דרישת הירושה - מחלקות אחרות יירשו ממנה.
    """

    @abstractmethod
    def detect(self, image_path):
        """פונקציה שחייבת להיות ממומשת במחלקות היורשות"""
        pass