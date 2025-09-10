from flask import Flask, render_template, request, redirect
import sqlite3

app = Flask(__name__)

# Function to create the customer table
def create_table():
    con = sqlite3.connect("customer.db")
    cur = con.cursor()
    cur.execute('''CREATE TABLE IF NOT EXISTS customer (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT,
                    Address TEXT,
                    SectorNo INTEGER,
                    NoOfConnections INTEGER,
                    OfficerId TEXT,
                    ReserviorId TEXT
                )''')
    
    # Create the locality table
    cur.execute('''CREATE TABLE IF NOT EXISTS locality (
                    id INTEGER PRIMARY KEY,
                    area_name TEXT ,
                    water_supply_date TEXT
                )''')           
    con.commit()
    con.close()

# Call the create_table function to ensure the table exists
create_table()

@app.route("/")
def add_customer():
    return render_template("add_cust.html")

@app.route("/save_details", methods=["POST", "GET"])
def save_details():
    if request.method == "POST":
        try:
            # Retrieve form data
            name = request.form["CustomerName"]
            Address = request.form["CustomerAddress"]
            SectorNo = request.form["SectorNo"]
            NoOfConnections = request.form["NoOfConnections"]
            OfficerId = request.form["OfficerId"]
            ReserviorId = request.form["ReserviorId"]
            area_name = request.form.get("AreaName")  # Use get to avoid errors if missing
            water_supply_date = request.form.get("WaterSupplyDate")  # Use get to avoid errors if missing
            
            # Connect to the database and insert data
            with sqlite3.connect("customer.db") as con:
                cur = con.cursor()
                # Insert into customer table
                cur.execute("INSERT INTO customer (name, Address, SectorNo, NoOfConnections, OfficerId, ReserviorId) VALUES (?, ?, ?, ?, ?, ?)",
                            (name, Address, SectorNo, NoOfConnections, OfficerId, ReserviorId))
                # Insert into locality table
                cur.execute("INSERT INTO locality (area_name, water_supply_date) VALUES (?, ?)",
                            (area_name, water_supply_date))
                con.commit()
                msg = "Customer Successfully Registered"
        except Exception as e:
            msg = f"Error: {str(e)}"
    return render_template("save.html", msg=msg)

@app.route("/view")
def view():
    try:
        con = sqlite3.connect("customer.db")
        con.row_factory = sqlite3.Row
        cur = con.cursor()
        
        # Adjusting the query to join customer and locality tables with LEFT JOIN
        cur.execute("""
            SELECT customer.id, customer.name, customer.Address, customer.SectorNo, 
                   customer.NoOfConnections, customer.OfficerId, customer.ReserviorId, 
                   locality.area_name, locality.water_supply_date
            FROM customer
            LEFT JOIN locality ON customer.SectorNo = locality.id
        """)
        
        rows = cur.fetchall()
    except Exception as e:
        return f"Error retrieving data: {e}"
    finally:
        con.close()
    
    return render_template("view.html", rows=rows)



@app.route("/delete")  
def delete():  
    return render_template("delete.html")  
 
@app.route("/deleterecord", methods=["POST"])  
def deleterecord():  
    id = request.form["id"]  
    with sqlite3.connect("customer.db") as con:  
        try:  
            cur = con.cursor()  
            cur.execute("DELETE FROM customer WHERE id = ?", (id,))
            con.commit()  
            msg = "Record successfully deleted" 
            
        except Exception as e:  
            msg = f"Error: {str(e)}" 
           
        return render_template("delete_record.html", msg=msg)
         

@app.route("/edit")  
def edit():  
    return render_template("edit.html") 

@app.route("/editrecord", methods=["POST"])
def editrecord():
    if request.method == "POST":
        try:
            id = request.form["id"]
            con = sqlite3.connect("customer.db")
            con.row_factory = sqlite3.Row
            cur = con.cursor()
            cur.execute("SELECT * FROM customer WHERE id = ?", (id,))
            row = cur.fetchone()
            con.commit()
            con.close()
            return render_template("edit_record.html", row=row)
        except Exception as e:
            return f"An error occurred: {e}"
    return render_template("edit_record.html")  # Render edit record template if no POST request

@app.route("/editedrecord", methods=['POST'])
def editedrecord():
    if request.method == 'POST':
        try:
            id = request.form["id"]  
            name = request.form["CustomerName"]  
            Address = request.form["CustomerAddress"]
            SectorNo = request.form["SectorNo"] 
            NoOfConnections = request.form["NoOfConnections"] 
            OfficerId = request.form["OfficerId"] 
            ReserviorId = request.form["ReserviorId"]  

            with sqlite3.connect("customer.db") as con:
                cur = con.cursor()   
                cur.execute("UPDATE customer SET name=?, Address=?, SectorNo=?, NoOfConnections=?, OfficerId=?, ReserviorId=? WHERE id=?", (name,Address, SectorNo,NoOfConnections , OfficerId , ReserviorId, id))  
                con.commit()  
                return redirect("/view")  
        except Exception as e:  
            msg = f"Error: {str(e)}"
            return render_template("new.html", msg=msg)  
    return redirect("/view") 




     


if __name__ == '__main__':
   app.run(debug=True)
