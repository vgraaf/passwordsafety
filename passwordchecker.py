#versie 0.6
import hashlib
import random
import string
import threading
import time
#change the 4 variables to see how they impact the time it takes for the computer to find the correct password
passwordcount=15000 #adjust as is best for CPU usage, how many more are allowed, the more effecient the scripg is
mini_chars=2 #minimum password length
maxi_chars=3 #maximum password length
CHARACTERS = (    string.ascii_lowercase #+ 
                    #string.ascii_uppercase +
                    #string.digits +
                #"!?&.,:;@#$%^*()-_=+[]{}<>/\\|~"
                )

passwords=["admin","abc123","12345","pass"] #some common passwords (wikipedia)
listmakecount=0
try_at=-1
_start_time = None
_running = False

true_unhashed=input("Input your unhashed password: ")
saltings=input("Input your salt (leave empty for none): ")
hashalgo=input("Input the used hashing algorithm (f.e. sha256, MD5): ")
print(f"Starting:\n{passwordcount} amount of passwords generated per batch")

def _timer_thread():
    global _start_time
    _start_time = time.monotonic()

def start_timer():
    #Starts the timer in a background thread.
    global _running
    if _running:
        return
    _running = True
    thread = threading.Thread(target=_timer_thread, daemon=True)
    thread.start()

def get_elapsed():
    if _start_time is None:
        return None
    totat =  time.monotonic() - _start_time
    hours = totat // 3600
    minu = (totat % 3600) // 60
    secs = totat % 60  
    hours=int(hours)
    minu=int(minu)
    secs=int(secs)
    return f"{hours} hours, {minu} minutes and {secs} seconds"

def check_for_doubles(made_concept):
    global passwords
    if made_concept in passwords:
        return True
    else:
        return False

def make_one_pass(min_chars=mini_chars, max_chars=maxi_chars):
    global CHARACTERS
    length = random.randint(min_chars, max_chars)
    word = ''.join(random.choice(CHARACTERS) for _ in range(length))
    return word
start=1
def generate_words(count=passwordcount, min_chars=mini_chars, max_chars=maxi_chars):
    global passwords,try_at,start
    passwords=["pass"]
    try_at=-1
    count = min(count, passwordcount)
    for _ in range(count):
        word = make_one_pass()

        while check_for_doubles(word):
            word = make_one_pass()

        passwords.append(word)
        start+=1
        if start % 500 == 0:
            print(start)
print("Made a new wordlist!")
generate_words()

true_hashed=""

#passwords.append(true_unhashed)
random.shuffle(passwords)
current_unhashed=""

def hash_password(data=true_unhashed, salt=saltings, algorithm=hashalgo) -> str:
    try:
        hasher = hashlib.new(algorithm)
    except ValueError:
        raise ValueError(f"Unsupported hash algorithm: {algorithm}")

    hasher.update((salt + data).encode("utf-8"))
    return hasher.hexdigest()
true_hashed=hash_password()

def hash_input(data=true_unhashed, salt=saltings, algorithm=hashalgo) -> str:
    try:
        hasher = hashlib.new(algorithm)
    except ValueError:
        raise ValueError(f"Unsupported hash algorithm: {algorithm}")

    hasher.update((salt + data).encode("utf-8"))
    return hasher.hexdigest()

def give_password():
    global try_at,current_unhashed
    item=hash_input(passwords[try_at])
    current_unhashed=passwords[try_at]
    return item

def repeat_call():
    global try_at
    try_at+=1
    return give_password()

def try_password():
    global current_unhashed,listmakecount
    while True:
        password = repeat_call()

        if password == true_hashed:
            print(f"Found: {current_unhashed}")
            print(f"{get_elapsed()}")
            print(f"Tried {try_at} incorrect passwords")
            break

        if try_at == len(passwords) - 1:
            print("Password not found.")  
            print("Generating a new wordlist...")          
            generate_words()
            print(listmakecount)
            listmakecount+=1

start_timer()
try_password()
