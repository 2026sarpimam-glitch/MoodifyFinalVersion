class Emotion:
    def __init__(self, name, intensity, description):
        self.name = name
        self.intensity = intensity  # בין 1 ל-10
        self.description = description

    def __str__(self):
        return f"{self.name} (עוצמה {self.intensity}): {self.description}"

