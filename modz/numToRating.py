# case 1:  return "F"
# case 2:  return "D-"
# case 3:  return "D"
# case 4:  return "D+"
# case 5:  return "C-"
# case 6:  return "C"
# case 7:  return "C+"
# case 8:  return "B-"
# case 9: return "B"
# case 10: return "B+"
# case 11: return "A-"
# case 12: return "A"
# case 13: return "A+"

def basenum(num):
    return num - (num%1)

def gradenum(num):
    return (basenum(num)+16)/3

def fracconvert(num):
    if num < (1/3):
        return num*.1
    elif num < (2/3):
        return (((num-(1/3))/(1/3))*0.4)+0.3
    else:
        return (((num-(2/3))/(1/3))*0.3)+0.7

def convert(num):
    if num < 2:
        num = num + 4
    elif 2 <= num < 3:
        num = ((num-2)*.3)+6
    elif 3 <= num < 4:
        num = ((num-3)*.4)+6.3
    elif 4 <= num < 5:
        num = ((num-4)*.3)+6.7
    elif 5 <= num < 6:
        num = ((num-5)*.3)+7
    elif 6 <= num < 7:
        num = ((num-6)*.4)+7.3
    elif 7 <= num < 8:
        num = ((num-7)*.3)+7.7
    elif 8 <= num < 9:
        num = ((num-8)*.3)+8
    elif 9 <= num < 10:
        num = ((num-9)*.4)+8.3
    elif 10 <= num < 11:
        num = ((num-10)*.3)+8.7
    elif 11 <= num < 12:
        num = ((num-11)*.3)+9
    elif 12 <= num < 13:
        num = ((num-12)*.4)+9.3
    else:
        num = ((num-13)*.3)+9.7
    return num


def numToRating(num):
    match num:
        case -1:  return "UNSEEN"
        case 0:  return "NO RATING"
        case 1:  return "F"
        case 2:  return "D-"
        case 3:  return "D"
        case 4:  return "D+"
        case 5:  return "C-"
        case 6:  return "C"
        case 7:  return "C+"
        case 8:  return "B-"
        case 9: return "B"
        case 10: return "B+"
        case 11: return "A-"
        case 12: return "A"
        case 13: return "A+"
        case _: return f"{round(convert(num),3)} (which is higher than {numToRating(num - num%1)} but lower than {numToRating((num - num%1) + 1)})"
