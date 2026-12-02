from django.db import migrations, models

class Migration(migrations.Migration):
    dependencies = [
        ("main", "0007_post_score"),
    ]

    operations = [
        migrations.RunSQL(
            sql="""
                CREATE TRIGGER vote_score_insert
                AFTER INSERT ON main_votepost
                BEGIN
                    UPDATE main_post
                    SET score = score + NEW.value
                    WHERE id = NEW.post_id;
                END;
            """,
            reverse_sql="DROP TRIGGER IF EXISTS vote_score_insert;",
        ),
        migrations.RunSQL(
            sql="""
                CREATE TRIGGER vote_score_delete
                AFTER DELETE ON main_votepost
                BEGIN
                    UPDATE main_post
                    SET score = score - OLD.value
                    WHERE id = OLD.post_id;
                END;
            """,
            reverse_sql="DROP TRIGGER IF EXISTS vote_score_delete;",
        ),
        migrations.RunSQL(
            sql="""
                CREATE TRIGGER vote_score_update
                AFTER UPDATE OF value, post_id ON main_votepost
                BEGIN
                    UPDATE main_post
                    SET score = score - OLD.value
                    WHERE id = OLD.post_id;

                    UPDATE main_post
                    SET score = score + NEW.value
                    WHERE id = NEW.post_id;
                END;
            """,
            reverse_sql="DROP TRIGGER IF EXISTS vote_score_update;",
        ),
    ]