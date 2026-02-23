import graphene
from models import load_data, filter_movies, add_entry, update_entry, delete_entry, get_movie_by_title
import uuid

# 1. Base Object containing all schema attributes
class MovieObject(graphene.ObjectType):
    id = graphene.String()
    title = graphene.String()
    type = graphene.String()
    description = graphene.String()
    release_year = graphene.Int()
    age_certification = graphene.String()
    runtime = graphene.Int()
    genres = graphene.List(graphene.String)
    production_countries = graphene.List(graphene.String)
    imdb_score = graphene.Float()

# 2. Define Query
class Query(graphene.ObjectType):
    get_movie = graphene.Field(MovieObject, title=graphene.String(required=True))
    
    search_movies = graphene.List(
        MovieObject, 
        movie_type=graphene.String(), 
        release_year=graphene.Int(),
        age_certification=graphene.String(),
        runtime=graphene.Int(),
        genres=graphene.List(graphene.String),
        production_countries=graphene.List(graphene.String),
        imdb_score=graphene.Float(),
        limit=graphene.Int()
    )

    def resolve_get_movie(self, info, title):
        data = get_movie_by_title(title)
        return MovieObject(**data) if data else None

    def resolve_search_movies(self, info, limit=10, **kwargs):
        if 'movie_type' in kwargs:
            kwargs['type'] = kwargs.pop('movie_type')
        results = filter_movies(limit=limit, **kwargs)
        return [MovieObject(**m) for m in results]

# 3. New Response Type for Mutations
class MovieMutationResponse(graphene.ObjectType):
    success = graphene.Boolean()
    message = graphene.String()
    movie = graphene.Field(MovieObject)

# 4. Mutations
class CreateMovie(graphene.Mutation):
    class Arguments:
        title = graphene.String(required=True)
        type = graphene.String(required=True)
        description = graphene.String()
        release_year = graphene.Int()
        age_certification = graphene.String()
        runtime = graphene.Int()
        genres = graphene.List(graphene.String)
        production_countries = graphene.List(graphene.String)
        imdb_score = graphene.Float()

    Output = MovieMutationResponse

    def mutate(self, info, title, type, **kwargs):
        # Default values if LLM omits the attribute
        new_entry = {
            "id": f"new_{uuid.uuid4().hex[:8]}",
            "title": title,
            "type": type,
            "description": kwargs.get('description', "No description provided"),
            "release_year": kwargs.get('release_year', 0),
            "age_certification": kwargs.get('age_certification', "Not Rated"),
            "runtime": kwargs.get('runtime', 0),
            "genres": kwargs.get('genres', []),
            "production_countries": kwargs.get('production_countries', []),
            "imdb_score": kwargs.get('imdb_score', 0.0)
        }
        add_entry(new_entry)
        return MovieMutationResponse(
            success=True, 
            message=f"Successfully created '{title}'.", 
            movie=MovieObject(**new_entry)
        )

class UpdateMovie(graphene.Mutation):
    class Arguments:
        title = graphene.String(required=True)
        type = graphene.String()
        description = graphene.String()
        release_year = graphene.Int()
        age_certification = graphene.String()
        runtime = graphene.Int()
        genres = graphene.List(graphene.String)
        production_countries = graphene.List(graphene.String)
        imdb_score = graphene.Float()

    Output = MovieMutationResponse

    def mutate(self, info, title, **kwargs):
        updated_data = update_entry(title, kwargs)
        if updated_data:
            return MovieMutationResponse(success=True, message=f"Successfully updated '{title}'.", movie=MovieObject(**updated_data))
        return MovieMutationResponse(success=False, message=f"Failed to update. Movie '{title}' not found in database.", movie=None)

class DeleteMovie(graphene.Mutation):
    class Arguments:
        title = graphene.String(required=True)

    Output = MovieMutationResponse

    def mutate(self, info, title):
        if delete_entry(title):
            return MovieMutationResponse(success=True, message=f"Successfully deleted '{title}'.", movie=None)
        return MovieMutationResponse(success=False, message=f"Failed to delete. Movie '{title}' not found.", movie=None)

class Mutation(graphene.ObjectType):
    create_movie = CreateMovie.Field()
    update_movie = UpdateMovie.Field()
    delete_movie = DeleteMovie.Field()

schema = graphene.Schema(query=Query, mutation=Mutation)