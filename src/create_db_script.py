import mysql.connector
import my_sql_utils


# define the schemas of the tables in the db
def define_tables_schemas():
    tables = {}

    #table 1 - film
    tables["film"] = """
    CREATE TABLE IF NOT EXISTS film(
    film_id INT NOT NULL,
    name VARCHAR(100),
    year INT,
    imdb_rating FLOAT,
    production_company VARCHAR(60),
    description TEXT,
    critic_review TEXT,
    PRIMARY KEY(film_id)
    );
    """
    # table 2 - genre
    tables["genre"] = """
    CREATE TABLE IF NOT EXISTS genre(
    genre_id INT NOT NULL,
    name VARCHAR(70),
    PRIMARY KEY(genre_id)
    );
    """
    # table 3 - film_genre
    tables["film_genre"] = """
    CREATE TABLE IF NOT EXISTS film_genre(
    film_id INT NOT NULL,
    genre_id INT NOT NULL,
    PRIMARY KEY(film_id, genre_id),
    CONSTRAINT film_genre_FK_film_id FOREIGN KEY (film_id)
        REFERENCES film(film_id) ON UPDATE CASCADE,
    CONSTRAINT film_genre_FK_genre_id FOREIGN KEY (genre_id)
        REFERENCES genre(genre_id) ON UPDATE CASCADE 
    );
    """
    # table 4 - best_picture_award
    tables["best_picture_award"] = """
    CREATE TABLE IF NOT EXISTS best_picture_award(
    film_id INT NOT NULL,
    won TINYINT(1),
    PRIMARY KEY(film_id),
    CONSTRAINT best_picture_award_FK_film_id FOREIGN KEY (film_id)
        REFERENCES film(film_id) ON UPDATE CASCADE 
    );
    """
    # table 5 - actor
    tables["actor"] = """
    CREATE TABLE IF NOT EXISTS actor(
    actor_id INT NOT NULL,
    name VARCHAR(60),
    PRIMARY KEY(actor_id)
    );
    """
    # table 6 - film_actor
    tables["film_actor"] = """
    CREATE TABLE IF NOT EXISTS film_actor(
    film_id INT NOT NULL,
    actor_id INT NOT NULL,
    PRIMARY KEY(film_id, actor_id),
    CONSTRAINT film_actor_FK_film_id FOREIGN KEY (film_id)
        REFERENCES film(film_id) ON UPDATE CASCADE,
    CONSTRAINT film_actor_FK_actor_id FOREIGN KEY (actor_id)
        REFERENCES actor(actor_id) ON UPDATE CASCADE 
    );
    """
    # table 7 - best_actor_award
    tables["best_actor_award"] = """
    CREATE TABLE IF NOT EXISTS best_actor_award(
    film_id INT NOT NULL,
    actor_id INT NOT NULL,
    won TINYINT(1),
    PRIMARY KEY(film_id, actor_id),
    CONSTRAINT best_actor_award_FK_film_id FOREIGN KEY (film_id)
        REFERENCES film(film_id) ON UPDATE CASCADE,
    CONSTRAINT best_actor_award_FK_actor_id FOREIGN KEY (actor_id)
        REFERENCES actor(actor_id) ON UPDATE CASCADE  
    );
    """

    return tables


# create db tables
def create_db():
    # connect to db
    con = my_sql_utils.connect_to_db()

    with con:
        cursor = con.cursor()

        # get table schemas as dictionary
        tables = define_tables_schemas()

        for table_name, creation_stmt in tables.items():
            try:
                print(f"creating table: {table_name}")
                cursor.execute(creation_stmt)
            except mysql.connector.Error as err:
                print(f"Error while creating {table_name}")
                cursor.close()
                con.close()
                raise Exception(str(err))
        cursor.close()

    con.close()
    return None


create_db()

