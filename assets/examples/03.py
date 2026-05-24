class Student:
    def __init__(self, name, major, gpa=0.0, year=1):
        self.name = name
        self.major = major
        self._gpa = gpa
        self._year = year

    @property
    def gpa(self):
        return self._gpa

    @gpa.setter
    def gpa(self, value):
        if value < 0 or value > 5.0:
            return
        self._gpa = value

    def is_excellent(self):
        return self._gpa >= 4.5

    def advance_year(self):
        if self._year < 5:
            self._year += 1
        return self._year


s1 = Student("Tóth Zsófia", "Informatika", 4.8, 4)

s1.gpa = 5.5
s1.gpa = 3.2
eredmeny1 = s1.gpa
eredmeny2 = s1.is_excellent()
eredmeny3 = s1.advance_year()
eredmeny4 = s1.advance_year()
