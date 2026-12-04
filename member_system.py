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
=======
class Member:
    def __init__(self, member, name):
        self.member_id = member
        self.name = name        
>>>>>>> ba0fccd0bb2e1270492e0fbf0238f28b11ac5e8e
