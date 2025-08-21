from flask import Flask, request
from flask_restful import Resource, Api

app = Flask(__name__)
api = Api(app)

# In-memory "DB"
posts = {}
next_id = 1


class PostListResource(Resource):
    def get(self):
        """GET /posts -> list all posts"""
        return {"posts": list(posts.values())}, 200

    def post(self):
        """POST /posts -> create a new post"""
        global next_id
        data = request.get_json()

        if not data:
            return {"message": "JSON body required"}, 400

        title = data.get("title")
        content = data.get("content")
        author = data.get("author", "Anonymous")

        errors = {}
        if not title:
            errors["title"] = "title is required"
        if not content:
            errors["content"] = "content is required"
        if errors:
            return {"message": "Validation error", "errors": errors}, 400

        posts[next_id] = {
            "id": next_id,
            "title": title,
            "content": content,
            "author": author
        }
        created = posts[next_id]
        next_id += 1
        return {"message": "Post created", "post": created}, 201


class PostResource(Resource):
    def get(self, id):
        """GET /posts/<id> -> fetch one"""
        post = posts.get(id)
        if not post:
            return {"message": "Post not found"}, 404
        return post, 200

    def put(self, id):
        """PUT /posts/<id> -> update (partial allowed)"""
        post = posts.get(id)
        if not post:
            return {"message": "Post not found"}, 404

        data = request.get_json()
        if not data:
            return {"message": "JSON body required"}, 400

        if "title" in data and not data["title"]:
            return {"message": "Validation error", "errors": {"title": "title cannot be empty"}}, 400
        if "content" in data and not data["content"]:
            return {"message": "Validation error", "errors": {"content": "content cannot be empty"}}, 400

        post["title"] = data.get("title", post["title"])
        post["content"] = data.get("content", post["content"])
        post["author"] = data.get("author", post["author"])
        return {"message": "Post updated", "post": post}, 200

    def delete(self, id):
        """DELETE /posts/<id> -> remove"""
        deleted = posts.pop(id, None)
        if not deleted:
            return {"message": "Post not found"}, 404
        return {"message": "Post deleted", "post": deleted}, 200


# Routes
api.add_resource(PostListResource, "/posts")
api.add_resource(PostResource, "/posts/<int:id>")

if __name__ == "__main__":
    app.run(debug=True)
