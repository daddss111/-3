class Card:
    def __init__(self, suit, value):
        self.suit = suit
        self.value = value
        self.face_up = False

    def __repr__(self):
        return f"{self.value} of {self.suit}"