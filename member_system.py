<<<<<<< HEAD
class Member:
    def __init__(self, member, name):
        self.member = member
        self.name = name        
        self.borrowed_books = []
        self.borrow_history = []
    def to_dict(self):
        return {"member": self.member,
                "name": self.name, 
                "borrowed_books": [b.book for b in self.borrowed_books], 
                "borrow_history": [b.book for b in self.borrow_history]
                }    
