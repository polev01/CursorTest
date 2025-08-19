def polev(a,b):

  return a + b

#my comment

def get_int_input(prompt):
    while True:
        try:
            return int(input(prompt))
        except ValueError:
            print("Ошибка! Введите целое число.")

a = get_int_input("Enter a: ")
b = get_int_input("Enter b: ")
result = polev(a, b)
print(result)