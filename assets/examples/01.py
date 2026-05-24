class Dog:
    def __init__(self, name, breed, age, vaccinated=False):
        self.name = name
        self.breed = breed
        self.age = age
        self.vaccinated = vaccinated

    def bark(self):
        return f"{self.name}: Vau vau!"

    def birthday(self):
        self.age += 1

    def is_old(self):
        return self.age > 8


dog1 = Dog("Buksi", "Labrador", 3)
dog2 = Dog("Rex", "Német juhász", 10, True)

dog1.birthday()
dog1.birthday()

eredmeny1 = dog1.age
eredmeny2 = dog1.is_old()
eredmeny3 = dog2.is_old()
eredmeny4 = dog1.vaccinated
eredmeny5 = dog1.bark()
