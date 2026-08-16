class Course:
    __id_counter = 1  # class attribute

    def __init__(self, name):
        self.course_id = Course.__id_counter
        Course.__id_counter += 1

        self.name = name
        self.enrolled_students = []

    def __str__(self):
        return f"Course ID: {self.course_id}, Course Name: {self.name}, Students: {self.enrolled_students}"
    
    def __repr__(self):
        return f"Course ID: {self.course_id} name: {self.name}"

    def enroll_student(self, student_name: str = "test") -> None:
        """
        this function enrolls a student in the course . it takes the student 's name as an argument '
                
                
                Args: student_name(str): the name of student to enroll . defaults to"test"
                
                Returns:None 
                
                
                Example : c1 = courses("Ml") c1.enroll_student("George")
                
        """

        if student_name not in self.enrolled_students:
            self.enrolled_students.append(student_name)
            print(f"Student {student_name} has been enrolled in {self.name}")
        else:
            print(f"Student {student_name} has already enrolled in {self.name}")