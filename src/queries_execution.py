import queries_db_script


def main():

    print("******* Example query 1 *******")
    print("(production_company, won_films_count)")
    queries_db_script.query_1(2000)  # only from year >= 2000
    print("----------------------------")

    print("******* Example query 2 *******")
    print("(genre, actor_name, film_count)")
    queries_db_script.query_2(8)  # only with num_films >= 8
    print("----------------------------")

    print("******* Example query 3 *******")
    print("(actor_name, film_score, personal_score)")
    queries_db_script.query_3()
    print("----------------------------")

    print("******* Example query 4 *******")
    print("(film_name, critic_review, actor_won, film_won)")
    queries_db_script.query_4('Robert De Niro')  # actor_name = 'Robert De Niro'
    print("----------------------------")

    print("******* Example query 5 *******")
    print("(film_name, year, description, imdb_rating)")
    queries_db_script.query_5('love')  # word = 'love'
    print("----------------------------")

    print("******* Example query 6 *******")
    print("(genre, film_name, year, imdb_rating, won)")
    queries_db_script.query_6()
    print("----------------------------")


main()

