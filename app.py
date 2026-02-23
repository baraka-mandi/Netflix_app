from flask import Flask
from flask_graphql import GraphQLView
from schema import schema

app = Flask(__name__)

# Add the GraphQL endpoint
app.add_url_rule(
    '/graphql',
    view_func=GraphQLView.as_view(
        'graphql',
        schema=schema,
        graphiql=True # Enables the web interface for testing
    )
)

if __name__ == '__main__':
    print("Starting Flask Backend on Port 5001...")
    # CRITICAL: We enforce port 5001 here to match the frontend
    app.run(port=5001, debug=True)