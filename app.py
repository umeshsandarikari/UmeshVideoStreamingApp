import os
from flask import Flask, request, render_template, redirect, url_for, flash, send_from_directory
from config import Config
from models import mongo, create_indexes, create_user, get_user_by_username, create_video, get_video, add_like, count_likes, add_comment, get_comments
from werkzeug.security import generate_password_hash, check_password_hash
import storage, transcoding, ai_captioning, ai_sentiment, ai_moderation

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    mongo.init_app(app)
    with app.app_context():
        create_indexes()

    @app.route("/")
    def index():
        videos = list(mongo.db.videos.find().sort("created_at", -1).limit(30))
        return render_template("index.html", videos=videos)

    @app.route("/signup", methods=["GET", "POST"])
    def signup():
        if request.method == "POST":
            username = request.form["username"]
            password = request.form["password"]
            if get_user_by_username(username):
                flash("Username already exists")
                return redirect(url_for("signup"))
            user_id = create_user(username, generate_password_hash(password))
            flash("Account created. Please log in.")
            return redirect(url_for("index"))
        return render_template("signup.html")

    @app.route("/upload", methods=["GET", "POST"])
    def upload():
        if request.method == "POST":
            f = request.files.get("file")
            title = request.form.get("title", "Untitled")
            # Save locally first
            local_path, unique_name = storage.save_locally(f, f.filename)
            # Transcode
            mp4_path = os.path.join(os.path.dirname(local_path), f"mp4_{unique_name}.mp4")
            transcoding.transcode_to_mp4(local_path, mp4_path)
            thumb_path = os.path.join(os.path.dirname(local_path), f"thumb_{unique_name}.jpg")
            transcoding.generate_thumbnail(mp4_path, thumb_path)
            metadata = transcoding.get_metadata(mp4_path)
            # Optionally upload to Azure
            try:
                blob_name = unique_name
                blob_url = storage.upload_to_azure(mp4_path, blob_name)
            except Exception as e:
                blob_url = None
            video_id = create_video(user_id="000000000000000000000000", title=title, filename=unique_name, thumbnail=os.path.basename(thumb_path), metadata=metadata)
            # Call moderation & captions asynchronously in real app (here simplified)
            moderation = ai_moderation.submit_video_for_moderation(blob_url or mp4_path)
            captions_vtt = ai_captioning.transcribe_from_blob(blob_url or mp4_path)
            # Save captions to disk for demo
            captions_file = os.path.join(Config.UPLOAD_FOLDER, f"{video_id}.vtt")
            with open(captions_file, "w") as g:
                g.write(captions_vtt)
            return redirect(url_for("view_video", video_id=video_id))
        return render_template("upload.html")

    @app.route("/video/<video_id>")
    def view_video(video_id):
        video = get_video(video_id)
        if not video:
            return "Not found", 404
        likes = count_likes(video_id)
        comments = get_comments(video_id)
        return render_template("view_video.html", video=video, likes=likes, comments=comments)

    @app.route("/uploads/<filename>")
    def uploads(filename):
        return send_from_directory(Config.UPLOAD_FOLDER, filename)

    @app.route("/api/like", methods=["POST"])
    def api_like():
        user_id = request.form.get("user_id")
        video_id = request.form.get("video_id")
        add_like(user_id, video_id)
        return {"likes": count_likes(video_id)}

    @app.route("/api/comment", methods=["POST"])
    def api_comment():
        user_id = request.form.get("user_id")
        video_id = request.form.get("video_id")
        text = request.form.get("text")
        sentiment_info = ai_sentiment.analyze_sentiment(text)
        comm_id = add_comment(user_id, video_id, text, sentiment=sentiment_info.get("sentiment"), score=sentiment_info.get("confidenceScores"))
        return {"comment_id": comm_id, "sentiment": sentiment_info}

    return app

if __name__ == "__main__":
    app = create_app()
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 8000)), debug=True)
