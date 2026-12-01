from flask import Flask, render_template, request, redirect
import mysql.connector

app = Flask(__name__)


# ==========================================================
# MYSQL DATABASE CONNECTION
# ==========================================================

def get_db_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="Sahanaattar#786",
        database="lostfounddb"
    )


# ==========================================================
# CHECK STUDENT
# If student does not exist, create the student automatically
# ==========================================================

def ensure_student(cursor, student_id):

    # Check whether the student already exists
    cursor.execute(
        "SELECT Student_ID FROM Student WHERE Student_ID = %s",
        (student_id,)
    )

    student = cursor.fetchone()

    # If student does not exist, create a new student
    if student is None:
        cursor.execute(
            "INSERT INTO Student (Student_ID) VALUES (%s)",
            (student_id,)
        )


# ==========================================================
# HOME PAGE
# ==========================================================

@app.route("/")
def home():
    return render_template("index.html")


# ==========================================================
# REPORT LOST ITEM
# ==========================================================

@app.route("/lost", methods=["GET", "POST"])
def lost_item():

    if request.method == "POST":

        try:
            student_id = int(request.form["student_id"])
            item_name = request.form["item_name"]
            description = request.form["description"]
            lost_date = request.form["lost_date"]
            lost_location = request.form["lost_location"]

            db = get_db_connection()
            cursor = db.cursor()

            # Automatically create student if not already present
            ensure_student(cursor, student_id)

            # Insert lost item
            cursor.execute(
                """
                INSERT INTO Lost_Item
                (
                    Student_ID,
                    Item_Name,
                    Description,
                    Lost_Date,
                    Lost_Location,
                    Status
                )
                VALUES (%s, %s, %s, %s, %s, %s)
                """,
                (
                    student_id,
                    item_name,
                    description,
                    lost_date,
                    lost_location,
                    "Open"
                )
            )

            db.commit()

            cursor.close()
            db.close()

            return redirect("/items")

        except ValueError:
            return "Invalid Student ID. Please enter numbers only."

        except Exception as e:
            return f"Error while reporting lost item: {e}"

    return render_template("lost.html")


# ==========================================================
# REPORT FOUND ITEM
# ==========================================================

@app.route("/found", methods=["GET", "POST"])
def found_item():

    if request.method == "POST":

        try:
            student_id = int(request.form["student_id"])
            item_name = request.form["item_name"]
            description = request.form["description"]
            found_date = request.form["found_date"]
            found_location = request.form["found_location"]

            db = get_db_connection()
            cursor = db.cursor()

            # Automatically create student if not already present
            ensure_student(cursor, student_id)

            # Insert found item
            cursor.execute(
                """
                INSERT INTO Found_Item
                (
                    Student_ID,
                    Item_Name,
                    Description,
                    Found_Date,
                    Found_Location,
                    Status
                )
                VALUES (%s, %s, %s, %s, %s, %s)
                """,
                (
                    student_id,
                    item_name,
                    description,
                    found_date,
                    found_location,
                    "Unclaimed"
                )
            )

            db.commit()

            cursor.close()
            db.close()

            return redirect("/items")

        except ValueError:
            return "Invalid Student ID. Please enter numbers only."

        except Exception as e:
            return f"Error while reporting found item: {e}"

    return render_template("found.html")


# ==========================================================
# BROWSE ITEMS
# ==========================================================

@app.route("/items")
def items():

    db = get_db_connection()
    cursor = db.cursor(dictionary=True)

    # ------------------------------------------------------
    # GET LOST ITEMS
    # ------------------------------------------------------

    cursor.execute(
        """
        SELECT
            Lost_ID AS Item_ID,
            Student_ID,
            Item_Name,
            Description,
            Lost_Date AS Item_Date,
            Lost_Location AS Item_Location,
            Status,
            'LOST' AS Item_Type
        FROM Lost_Item
        """
    )

    lost_items = cursor.fetchall()

    # ------------------------------------------------------
    # GET FOUND ITEMS
    # ------------------------------------------------------

    cursor.execute(
        """
        SELECT
            Found_ID AS Item_ID,
            Student_ID,
            Item_Name,
            Description,
            Found_Date AS Item_Date,
            Found_Location AS Item_Location,
            Status,
            'FOUND' AS Item_Type
        FROM Found_Item
        """
    )

    found_items = cursor.fetchall()

    # ------------------------------------------------------
    # COMBINE LOST AND FOUND ITEMS
    # ------------------------------------------------------

    all_items = lost_items + found_items

    # ------------------------------------------------------
    # REMOVE DUPLICATE-LOOKING ITEMS
    # ------------------------------------------------------

    unique_items = []

    for item in all_items:

        duplicate = False

        for existing in unique_items:

            if (
                str(item["Item_Name"]).lower()
                ==
                str(existing["Item_Name"]).lower()

                and

                str(item["Description"]).lower()
                ==
                str(existing["Description"]).lower()

                and

                str(item["Item_Location"]).lower()
                ==
                str(existing["Item_Location"]).lower()
            ):
                duplicate = True
                break

        if not duplicate:
            unique_items.append(item)

    # ------------------------------------------------------
    # SORT ITEMS BY DATE
    # ------------------------------------------------------

    unique_items.sort(
        key=lambda item: str(item["Item_Date"]),
        reverse=True
    )

    cursor.close()
    db.close()

    return render_template(
        "items.html",
        found_items=unique_items
    )


# ==========================================================
# CLAIM ITEM
# ==========================================================

@app.route("/claim", methods=["GET", "POST"])
def claim():

    if request.method == "POST":

        try:
            student_id = int(request.form["student_id"])
            found_id = int(request.form["found_id"])

            db = get_db_connection()
            cursor = db.cursor()

            # Automatically create student if not already present
            ensure_student(cursor, student_id)

            # Insert claim
            cursor.execute(
                """
                INSERT INTO Claim
                (
                    Student_ID,
                    Found_ID,
                    Claim_Date,
                    Claim_Status
                )
                VALUES (%s, %s, CURDATE(), %s)
                """,
                (
                    student_id,
                    found_id,
                    "Pending"
                )
            )

            db.commit()

            cursor.close()
            db.close()

            return redirect("/items")

        except ValueError:
            return "Invalid Student ID or Found Item ID."

        except Exception as e:
            return f"Error while claiming item: {e}"

    return render_template("claim.html")


# ==========================================================
# OLD HTML LINKS
# Redirect old .html URLs to Flask routes
# ==========================================================

@app.route("/index.html")
def old_home():
    return redirect("/")


@app.route("/lost.html")
def old_lost():
    return redirect("/lost")


@app.route("/found.html")
def old_found():
    return redirect("/found")


@app.route("/items.html")
def old_items():
    return redirect("/items")


@app.route("/claim.html")
def old_claim():
    return redirect("/claim")


# ==========================================================
# RUN FLASK APPLICATION
# ==========================================================

if __name__ == "__main__":
    app.run(debug=False)