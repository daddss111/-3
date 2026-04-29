from deck import Deck

deck = Deck()
deck.shuffle()

for i in range(5):
    print(deck.draw())