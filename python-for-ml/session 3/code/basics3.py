def my_sum(a, b):
    return a + b 



def get_info(name:str,age:int): #type hint (doc string)
    '''function for person information get the name andd age and call back again to user
Args:
    param_1: name get The name of the person
    type of param_1 : str
    param_2: age get the age from user
    type of param_2 : int
    return: this function return the name and age 
    type_return: str,int

    '''
    return f"my name is {name} and my age is {age}"

get_info ("menna",21)