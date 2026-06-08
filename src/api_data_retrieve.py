import pandas as pd
import mysql.connector
import math
import my_sql_utils


# load csv using pandas
def load_csv(path):
    df = pd.read_csv(path)
    df_dict = df.to_dict('dict')
    return df_dict


# returns mappings from names of films and actors to ids
def get_id_mappings(oscar_films_dict, awards_dict):
    film_id_dict = {}

    for item in oscar_films_dict["Film"].items():
        film_id = item[0]
        film_name = item[1]
        film_year = oscar_films_dict["Year of Release"][film_id]
        film_id_dict[(film_name, film_year)] = film_id

    actor_id_dict = {}

    actor_counter = 0
    for item in awards_dict["category"].items():
        row_index = item[0]
        category = item[1]
        # only for relevant categories
        if (category == "ACTOR" or category == "ACTRESS"
                or category == "ACTOR IN A LEADING ROLE" or category == "ACTRESS IN A LEADING ROLE"):
            name = awards_dict["name"][row_index]

            if name in actor_id_dict: # actor already in dict - then only add the row index
                actor_id_dict[name][1].append(row_index)
            else: # actor isn't already in dict
                actor_id_dict[name] = (actor_counter, [row_index]) # value = (actor_id, row_index_list)
                actor_counter += 1

    return film_id_dict, actor_id_dict


# get a dictionary with pre-built insert statements
def get_transactions_stmt():
    transactions = {}

    transactions["into_film"] = """
    INSERT INTO film 
    (film_id, name, year, imdb_rating, production_company, description, critic_review) 
    VALUES (%s, %s, %s, %s, %s, %s, %s)
    """
    transactions["into_genre"] = """
    INSERT INTO genre 
    (genre_id, name) 
    VALUES (%s, %s)
    """
    transactions["into_film_genre"] = """
    INSERT INTO film_genre 
    (film_id, genre_id) 
    VALUES (%s, %s)
    """
    transactions["into_best_picture_award"] = """
    INSERT INTO best_picture_award 
    (film_id, won) 
    VALUES (%s, %s)
    """
    transactions["into_actor"] = """
    INSERT INTO actor 
    (actor_id, name) 
    VALUES (%s, %s)
    """
    transactions["into_film_actor"] = """
    INSERT INTO film_actor 
    (film_id, actor_id) 
    VALUES (%s, %s)
    ON DUPLICATE KEY UPDATE film_id = film_id
    """
    transactions["into_best_actor_award"] = """
    INSERT INTO best_actor_award 
    (film_id, actor_id, won) 
    VALUES (%s, %s, %s)
    """
    return transactions


# convert a list of values to a valid sql tuple
def to_sql_tuple(values_lst):
    for i in range(len(values_lst)):
        if isinstance(values_lst[i], float):
            if math.isnan(values_lst[i]):
                values_lst[i] = None
    return tuple(values_lst)


# split and strip str
def str_trim(st):
    if isinstance(st, float):
        return [None]
    else:
        x = st.split(',')
        for i in range(len(x)):
            x[i] = x[i].strip()
        return x


# main function to retrieve data
def main_data_retrieve():

    oscar_films_dict = load_csv("oscars_df.csv")
    # relevant cols:
    # ["Film"] = film_name
    # ["Award"] = Winner/Nominee
    # ["Year of Release"] = year
    # ["Movie Genre"] = genre, genre, ...
    # ["IMDB Rating"] = imdb_rating
    # ["Movie Info"] = description
    # ["Critic Consensus"] = critic_review
    # ["Actors"] = actor, actor, ...
    # ["Production Company"] = production_company (snip on ',')
    # print(type(oscar_films_dict["Movie Info"][1]))
    # if isinstance(oscar_films_dict["Movie Info"][1], float):
    #     print("nan")
    actor_awards_dict = load_csv("the_oscar_award.csv")
    # relevant cols:
    # ["category"] = ACTOR, ACTRESS or ACTOR IN A LEADING ROLE, ACTRESS IN A LEADING ROLE
    # ["name"] = actor_name
    # ["film"] = film_name
    # ["winner"] = FALSE, TRUE
    # ["year_film"] = year

    # get mapping from names to ids
    oscar_film_id_dict, oscar_actor_id_dict = get_id_mappings(oscar_films_dict, actor_awards_dict)
    upper_limit_film_index = len(oscar_film_id_dict) # last index of oscar film
    genre_id_dict = {}

    # try to establish connection to db
    con = my_sql_utils.connect_to_db()

    transactions = get_transactions_stmt()  # sql insertion statements
    with con:
        cursor = con.cursor()
        values = []

        # 0) ********************** iterate over oscar movies **********************

        for film_key in oscar_film_id_dict:
            film_id = oscar_film_id_dict[film_key]
            film_name, film_year = film_key
            try:
                # insert to film table
                print(f"inserting film: {film_name} ({film_year})")
                values = [film_id, film_name, film_year, oscar_films_dict["IMDB Rating"][film_id],
                          str_trim(oscar_films_dict["Production Company"][film_id])[0], oscar_films_dict["Movie Info"][film_id],
                          oscar_films_dict["Critic Consensus"][film_id]]
                cursor.execute(transactions["into_film"], to_sql_tuple(values))

                # insert to best_picture_award table
                won = 0
                if oscar_films_dict["Award"][film_id] == "Winner":
                    won = 1
                values = [film_id, won]
                cursor.execute(transactions["into_best_picture_award"], to_sql_tuple(values))

                # 0.1) iterate over film genres

                # go over all genres of this film
                for genre in str_trim(oscar_films_dict["Movie Genre"][film_id]):
                    if genre is not None:
                        if genre not in genre_id_dict: #add to genre table if not there
                            genre_id_dict[genre] = len(genre_id_dict)
                            values = [genre_id_dict[genre], genre]
                            cursor.execute(transactions["into_genre"], to_sql_tuple(values))

                        # insert to film_genre table
                        values = [film_id, genre_id_dict[genre]]
                        cursor.execute(transactions["into_film_genre"], to_sql_tuple(values))

                con.commit()

            except mysql.connector.Error as err:
                print(f"Error while inserting tuple: {to_sql_tuple(values)}")
                cursor.close()
                con.close()
                raise Exception(str(err))

        # 1) ****************** iterate over actors nominated for oscar ******************
        for actor_name in oscar_actor_id_dict:
            actor_id = oscar_actor_id_dict[actor_name][0]

            try:
                print(f"inserting actor: {actor_name}")
                values = [actor_id, actor_name]
                cursor.execute(transactions["into_actor"], to_sql_tuple(values))

                for index in oscar_actor_id_dict[actor_name][1]: # iterates over films the actor was nominated for
                    film_name = actor_awards_dict["film"][index]
                    film_year = actor_awards_dict["year_film"][index]
                    film_key = (film_name, film_year)

                    # add film to id dict and DB if not there
                    if film_key not in oscar_film_id_dict:
                        oscar_film_id_dict[film_key] = len(oscar_film_id_dict)
                        values = [oscar_film_id_dict[film_key], film_name, film_year,
                                  None, None, None, None]
                        cursor.execute(transactions["into_film"], to_sql_tuple(values))

                        # add to film_actor table (will be added in iteration 2 if film was already in dict)
                        values = [oscar_film_id_dict[film_key], actor_id]
                        cursor.execute(transactions["into_film_actor"], to_sql_tuple(values))

                    # add to best_actor_award table
                    won = 0
                    if actor_awards_dict["winner"][index]:  # == True
                        won = 1
                    values = [oscar_film_id_dict[film_key], actor_id, won]
                    cursor.execute(transactions["into_best_actor_award"], to_sql_tuple(values))

                con.commit()

            except mysql.connector.Error as err:
                print(f"Error while inserting tuple: {to_sql_tuple(values)}")
                cursor.close()
                con.close()
                raise Exception(str(err))

        # 2) ****************** iterate over actors in oscar movies *******************
        
        # re-format actors_id_mappings to have only the id as value
        oscar_actor_id_dict = {k: v[0] for k, v in oscar_actor_id_dict.items()}

        for film_key in oscar_film_id_dict:
            film_id = oscar_film_id_dict[film_key]

            if film_id < upper_limit_film_index:
                try:
                    # 2.1) iterate over film actors
                    for actor_name in str_trim(oscar_films_dict["Actors"][film_id]):
                        if actor_name is not None:
                            # insert new actors "found"
                            if actor_name not in oscar_actor_id_dict: # add actor_id to mapping
                                oscar_actor_id_dict[actor_name] = len(oscar_actor_id_dict)
                                print(f"inserting (new) actor: {actor_name}")
                                values = [oscar_actor_id_dict[actor_name], actor_name]
                                cursor.execute(transactions["into_actor"], to_sql_tuple(values))

                            # insert to film_actor table
                            print(f"inserting films of actor: {actor_name}, {film_key} ({film_id})")
                            values = [film_id, oscar_actor_id_dict[actor_name]]
                            cursor.execute(transactions["into_film_actor"], to_sql_tuple(values))

                    con.commit()

                except mysql.connector.Error as err:
                    print(f"Error while inserting tuple: {to_sql_tuple(values)}  (film = ({film_key}))")
                    cursor.close()
                    con.close()
                    raise Exception(str(err))

        cursor.close()
    con.close()
    print("-------- Data inserted to DB --------")

    # create indices
    print("***** Creating Indices *****")
    create_indices()

    return None


# create indices function
def create_indices():
    # try to establish connection to db
    con = my_sql_utils.connect_to_db()

    with con:
        cursor = con.cursor()
        full_text = {'fulltext_description': ("film", "description"), 'fulltext_critic_review': ("film", "critic_review")}
        indices = {'year_indx': ("film", "year"), 'actor_name_indx': ("actor", "name"), 'best_pic_won_indx': ("best_picture_award", "won"),
                   'best_actor_won_indx': ("best_actor_award", "won"), 'imdb_rating_indx': ("film", "imdb_rating")}

        try:
            for item in full_text.items():
                stmt = f"CREATE FULLTEXT INDEX {item[0]} ON {item[1][0]} ({item[1][1]})"
                print(stmt)
                cursor.execute(stmt)

            for item in indices.items():
                stmt = f"CREATE INDEX {item[0]} ON {item[1][0]} ({item[1][1]})"
                print(stmt)
                cursor.execute(stmt)

        except mysql.connector.Error as err:
            print(f"Error while adding index {item[0]} to {item[1][0]}")
            cursor.close()
            con.close()
            raise Exception(str(err))
        cursor.close()
    con.close()
    return None


main_data_retrieve()

