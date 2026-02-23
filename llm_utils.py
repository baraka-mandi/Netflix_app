import requests
import json
import re

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL_NAME = "llama3.2"

SCHEMA_DEF = """
type MovieObject {
  id: String
  title: String
  type: String
  description: String
  releaseYear: Int
  ageCertification: String
  runtime: Int
  genres: [String]
  productionCountries: [String]
  imdbScore: Float
}

type Query {
  getMovie(title: String!): MovieObject
  searchMovies(movieType: String, releaseYear: Int, ageCertification: String, runtime: Int, genres: [String], productionCountries: [String], imdbScore: Float, limit: Int): [MovieObject]
}

type MovieMutationResponse {
  success: Boolean
  message: String
  movie: MovieObject
}

type Mutation {
  createMovie(title: String!, type: String!, description: String, releaseYear: Int, ageCertification: String, runtime: Int, genres: [String], productionCountries: [String], imdbScore: Float): MovieMutationResponse
  updateMovie(title: String!, type: String, description: String, releaseYear: Int, ageCertification: String, runtime: Int, genres: [String], productionCountries: [String], imdbScore: Float): MovieMutationResponse
  deleteMovie(title: String!): MovieMutationResponse
}
"""

def generate_graphql_from_text(prompt_text):
    system_prompt = f"""
    You are a precise GraphQL Translator. Convert natural language into GraphQL queries based strictly on this schema.

    ### SCHEMA:
    {SCHEMA_DEF}

    ### CRITICAL RULES:
    1. MISSING ATTRIBUTES: If the user does not mention a field, DO NOT include it in the query arguments. You must omit it entirely. NEVER write `null`, `""`, or `[]`.
    2. MUTATIONS: DO NOT include the response payload (like `{{ success message }}`) for createMovie, updateMovie, and deleteMovie mutations. Just end with the closing parenthesis of the arguments and the closing brace.
    3. FIELD SELECTION: For queries, always return all fields in the response payload (i.e., `{{ id title type description releaseYear ageCertification runtime genres productionCountries imdbScore }}`).
    4. DEFAULT LIMIT: If the user asks for a list without specifying a number, add `limit: 100` to `searchMovies`.
    
    ### EXAMPLES:
    User: "List 5 PG-13 comedies"
    GraphQL: query {{ searchMovies(limit: 5, ageCertification: "PG-13", genres: ["comedy"]) {{ id title type description releaseYear ageCertification runtime genres productionCountries imdbScore }} }}

    User: "Add a movie called 'Inception' released in 2010"
    GraphQL: mutation {{ createMovie(title: "Inception", type: "MOVIE", releaseYear: 2010) }}

    User: "Change the runtime of 'The Matrix' to 150"
    GraphQL: mutation {{ updateMovie(title: "The Matrix", runtime: 150) }}

    User: "Delete the movie Titanic"
    GraphQL: mutation {{ deleteMovie(title: "Titanic") }}
    """

    payload = {
        "model": MODEL_NAME,
        "prompt": f"{system_prompt}\n\nUser Request: {prompt_text}\nGraphQL:",
        "stream": False,
        "options": {
            "temperature": 0.0 # Force extreme precision
        }
    }

    try:
        response = requests.post(OLLAMA_URL, json=payload)
        response.raise_for_status()
        result = response.json().get("response", "")
        
        # 1. Cleanup markdown and text
        clean_result = re.sub(r'```(?:graphql)?', '', result).replace('```', '').strip()
        
        # 2. Fix the "utation" typo if the LLM swallowed the 'm' (or manual copy/paste error)
        if clean_result.lower().startswith("utation"):
            clean_result = "m" + clean_result
            
        match = re.search(r'(query|mutation)\s*\{.*\}', clean_result, re.DOTALL | re.IGNORECASE)
        final_query = match.group(0) if match else clean_result
        
        # 3. SCRUB ROGUE ARGUMENTS: Strip out any null, empty arrays, or empty strings
        final_query = re.sub(r'\w+:\s*null,?\s*', '', final_query)   # Removes runtime: null
        final_query = re.sub(r'\w+:\s*\[\],?\s*', '', final_query)    # Removes genres: []
        final_query = re.sub(r'\w+:\s*\"\",?\s*', '', final_query)    # Removes ageCertification: ""
        final_query = re.sub(r',\s*\)', ')', final_query)             # Cleans up trailing commas: `title: "A", )` -> `title: "A")`
        
        # 4. AUTOMATIC MUTATION PAYLOAD INJECTION (Now returning ALL columns)
        ALL_FIELDS = "id title type description releaseYear ageCertification runtime genres productionCountries imdbScore"
        
        if final_query.strip().lower().startswith("mutation"):
            if "{" not in final_query.split(")")[-1]:
                if "deleteMovie" in final_query:
                    final_query = re.sub(r'\)\s*\}', ') { success message } }', final_query)
                elif "createMovie" in final_query or "updateMovie" in final_query:
                    # Injects success, message, and EVERY column into the return payload
                    final_query = re.sub(r'\)\s*\}', f') {{ success message movie {{ {ALL_FIELDS} }} }} }}', final_query)
            
        return final_query

    except Exception as e:
        return f"Error connecting to Ollama: {str(e)}"