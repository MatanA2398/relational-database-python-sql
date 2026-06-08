import mysql.connector
import my_sql_utils


# generic query execution function
def execute_query(query, parameters):
    # try to establish connection
    con = my_sql_utils.connect_to_db()

    with con:
        cursor = con.cursor()

        try:
            cursor.execute(query, parameters)

            rows = cursor.fetchall()
            for rows in rows:
                print(rows)

        except mysql.connector.Error as err:
            print("Error while executing query")
            cursor.close()
            con.close()
            raise Exception(str(err))

        cursor.close()
    con.close()
    return None


def query_1(year):
    query = """
    WITH TMP AS (
    SELECT production_company, COUNT(*) as won_film_count
    FROM film, best_picture_award
    WHERE film.film_id = best_picture_award.film_id 
    AND best_picture_award.won = 1
    AND year >= %s
    AND production_company IS NOT NULL
    GROUP BY production_company
    )
    
    SELECT production_company, won_film_count
    FROM TMP
    WHERE won_film_count >= (
        SELECT AVG(won_film_count)
        FROM TMP
        )
    ORDER BY won_film_count DESC
    """
    parameters = (year,)

    execute_query(query, parameters)
    return None


def query_2(num_films):
    query = """
    SELECT genre.name AS genre, actor.name AS actor_name,
            COUNT(film.film_id) AS film_count
    FROM 
        genre, film, film_genre, film_actor, actor
    WHERE 
        genre.genre_id = film_genre.genre_id
        AND film_genre.film_id = film.film_id
        AND film.film_id = film_actor.film_id
        AND film_actor.actor_id = actor.actor_id
    GROUP BY 
        genre.genre_id, actor.actor_id
    HAVING 
        COUNT(film.film_id) >= %s
    """
    parameters = (num_films,)
    execute_query(query, parameters)

    return None


def query_3():
    query = """
    WITH FilmScores AS(
        SELECT actor.actor_id, actor.name AS actor_name,
        CAST(SUM(best_picture_award.won)AS FLOAT)/
        COUNT(best_picture_award.film_id) AS film_score
        
        FROM actor, film_actor, best_picture_award
        WHERE actor.actor_id = film_actor.actor_id AND film_actor.film_id = best_picture_award.film_id
        GROUP BY actor.actor_id, actor.name
    ),
    PersonalScores AS(
        SELECT actor.actor_id,
        CAST(SUM(best_actor_award.won)AS FLOAT)/
        COUNT(best_actor_award.actor_id) AS personal_score
        
        FROM actor, best_actor_award
        WHERE actor.actor_id = best_actor_award.actor_id
        GROUP BY actor.actor_id
    ),
    Averages AS(
        SELECT
            AVG(film_score) AS avg_film_score,
            AVG(personal_score) AS avg_personal_score
        
        FROM(
            SELECT FilmScores.actor_id, FilmScores.film_score, PersonalScores.personal_score
            FROM FilmScores,PersonalScores
            WHERE FilmScores.actor_id = PersonalScores.actor_id
            )AS Combined_scores
    )
    SELECT FilmScores.actor_name, FilmScores.film_score, PersonalScores.personal_score
    FROM FilmScores,PersonalScores, Averages
    WHERE FilmScores.actor_id = PersonalScores.actor_id
    AND FilmScores.film_score >= Averages.avg_film_score
    AND PersonalScores.personal_score >= Averages.avg_personal_score
    
    ORDER BY actor_name
    """
    parameters = ()
    execute_query(query, parameters)

    return None


def query_4(actor_name):
    query = """
    SELECT f.name AS film_name, f.critic_review, bpa.won AS film_won,baw.won AS actor_won
    
    FROM film f
    JOIN film_actor fa ON fa.film_id = f.film_id
    JOIN actor a ON a.actor_id = fa.actor_id
    JOIN best_actor_award baw ON baw.film_id = f.film_id AND baw.actor_id = a.actor_id
    JOIN best_picture_award bpa ON bpa.film_id = f.film_id
     
    WHERE a.name = %s
    AND MATCH(f.critic_review) AGAINST ("%s" IN BOOLEAN MODE)
    AND (bpa.won = 1 OR baw.won = 1) 
    """
    parameters = (actor_name,actor_name)
    execute_query(query, parameters)

    return None


def query_5(word):
    query = """
    SELECT film.name AS film_name, film.year, film.description, film.imdb_rating
    FROM film
    WHERE match(film.description) against(%s)
    AND exists(
        SELECT *
        FROM film_actor, best_actor_award
        WHERE film_actor.actor_id = best_actor_award.actor_id
        AND film_actor.film_id = film.film_id
        AND best_actor_award.won = 1
    ) 
    """
    parameters = (word,)
    execute_query(query, parameters)

    return None


def query_6():
    query = """
    select g.name AS genre, f.name AS best_film, f.year, f.imdb_rating, bp.won AS won_oscar
    FROM genre g
    JOIN film_genre fg ON g.genre_id = fg.genre_id
    JOIN film f ON f.film_id = fg.film_id
    JOIN (
        SELECT g.genre_id, MAX(imdb_rating) AS best_rating
        FROM genre g
        JOIN film_genre fg ON g.genre_id = fg.genre_id
        JOIN film f ON f.film_id = fg.film_id
        GROUP BY g.genre_id
        ) genre_best
        ON g.genre_id = genre_best.genre_id
        AND f.imdb_rating = genre_best.best_rating
    LEFT JOIN best_picture_award bp ON bp.film_id = f.film_id   
    """
    parameters = ()
    execute_query(query, parameters)

    return None


