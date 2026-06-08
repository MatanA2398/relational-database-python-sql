import mysql.connector


# connect to nova db function
def connect_to_db():
    try:
        con = mysql.connector.connect(
            host="localhost",
            port="3305",
            user="yiftachpeleg",
            password="yiftach82685",
            database="yiftachpeleg"
        )
    except mysql.connector.Error as err:
        raise Exception(str(err))
    else:
        return con
    return None


