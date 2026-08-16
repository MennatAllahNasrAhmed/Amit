class Student:
    
    __id_counter = 1  # class attribute

    def __init__(self, name):

        self.student_id = Student.__id_counter
        Student.__id_counter += 1

        self.name = name
        self.grades = {}
        self.enrolled_courses = []

    def __str__(self):
        return f"Student ID: {self.student_id} name: {self.name}, Grades: {self.grades}, Courses: {self.enrolled_courses}"

    def __repr__(self):
        return f"Student ID: {self.student_id} name: {self.name}"

    def add_grade(self, course_id, grade):
        self.grades[course_id] = grade

    def enrolled_in_course(self, course):
        self.enrolled_courses.append(course)