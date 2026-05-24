import hashlib
import os
import re
import joblib
from sklearn.ensemble import RandomForestClassifier

print("===== WELCOME TO THE LOGIN AUTHENTICATION SYSTEM =====")

file_name = "users.txt"
model_file = "password_model.pkl"

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def featurize(pw):
    return [
        len(pw),
        int(bool(re.search(r'[a-z]', pw))),
        int(bool(re.search(r'[A-Z]', pw))),
        int(bool(re.search(r'\d', pw))),
        int(bool(re.search(r'\W', pw))),
        sum(c.isdigit() for c in pw),
    ]

def train_model():
    data = [
        ("password123", 0), ("P@ssw0rd!", 1), ("123456", 0),
        ("Qwerty#2020", 1), ("letmein", 0), ("Strong!Pass99", 1),
        ("abc", 0), ("My_S3cret", 1), ("iloveyou", 0), ("Hello@2024", 1)
    ]
    X = [featurize(p) for p, label in data]
    y = [label for p, label in data]
    model = RandomForestClassifier(n_estimators=40, random_state=1)
    model.fit(X, y)
    joblib.dump(model, model_file)
    print(" ML model trained and saved successfully!")
    return model

if os.path.exists(model_file):
    pw_model = joblib.load(model_file)
    print(" Password strength model loaded successfully!")
else:
    pw_model = train_model()

if not os.path.exists(file_name):
    open(file_name, "w").close()

while True:
    print("\nSelect an option:")
    print("1. Register")
    print("2. Login")
    print("3. Exit")

    choice = input("Enter your choice (1/2/3): ")

    if choice == "1":
        username = input("Enter new username: ")
        password = input("Enter new password: ")
        confirm = input("Confirm password: ")

        if password != confirm:
            print(" Passwords do not match! Try again.")
            continue

        strength = pw_model.predict([featurize(password)])[0]
        if strength == 0:
            print(" Weak password detected! Try including upper case, digits, and symbols.")
            continue

        hashed = hash_password(password)

        with open(file_name, "r") as f:
            users = f.readlines()
            if any(username == line.split(",")[0] for line in users):
                print(" Username already exists! Try a different one.")
                continue

        with open(file_name, "a") as f:
            f.write(username + "," + hashed + "\n")
        print(" Registration successful!")

    elif choice == "2":
        username = input("Enter username: ")
        password = input("Enter password: ")
        hashed = hash_password(password)

        attempts = 3
        while attempts > 0:
            with open(file_name, "r") as f:
                users = f.readlines()
                found = False
                for line in users:
                    stored_user, stored_hash = line.strip().split(",")
                    if username == stored_user and hashed == stored_hash:
                        found = True
                        break
                if found:
                    print(" Login successful! Welcome,", username)
                    break
                else:
                    attempts -= 1
                    if attempts > 0:
                        print(f" Incorrect credentials! Try again ({attempts} attempts left).")
                        username = input("Enter username: ")
                        password = input("Enter password: ")
                        hashed = hash_password(password)
                    else:
                        print(" Login failed! No attempts left.")
            break

    elif choice == "3":
        print("Exiting system. Goodbye!")
        break

    else:
        print(" Invalid choice. Try again.")
