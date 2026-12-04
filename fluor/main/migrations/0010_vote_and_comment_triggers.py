from django.db import migrations

class Migration(migrations.Migration):
    dependencies = [
        ("main", "0009_votecomment_remove_votepost_unique_vote_and_more"),
    ]

    operations = [
        migrations.RunSQL(
            sql="""
                CREATE TRIGGER post_vote_score_insert
                AFTER INSERT ON main_votepost
                BEGIN
                    UPDATE main_post
                    SET score = score + NEW.value
                    WHERE id = NEW.post_id;
                END;
            """,
            reverse_sql="DROP TRIGGER IF EXISTS post_vote_score_insert;",
        ),
        migrations.RunSQL(
            sql="""
                CREATE TRIGGER post_vote_score_delete
                AFTER DELETE ON main_votepost
                BEGIN
                    UPDATE main_post
                    SET score = score - OLD.value
                    WHERE id = OLD.post_id;
                END;
            """,
            reverse_sql="DROP TRIGGER IF EXISTS post_vote_score_delete;",
        ),
        migrations.RunSQL(
            sql="""
                CREATE TRIGGER post_vote_score_update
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
            reverse_sql="DROP TRIGGER IF EXISTS post_vote_score_update;",
        ),
        migrations.RunSQL(
            sql="""
                        CREATE TRIGGER comments_count_insert
                        AFTER INSERT ON main_comment
                        BEGIN
                            UPDATE main_post
                            SET comments_count = comments_count + 1
                            WHERE id = NEW.post_id;
                        END;
                    """,
            reverse_sql="DROP TRIGGER IF EXISTS comments_count_insert;",
        ),
        migrations.RunSQL(
            sql="""
                        CREATE TRIGGER comments_count_delete
                        AFTER DELETE ON main_comment
                        BEGIN
                            UPDATE main_post
                            SET comments_count = comments_count - 1
                            WHERE id = OLD.post_id;
                        END;
                    """,
            reverse_sql="DROP TRIGGER IF EXISTS comments_count_delete;",
        ),
        migrations.RunSQL(
            sql="""
                CREATE TRIGGER comments_count_update
                AFTER UPDATE OF post_id ON main_comment
                WHEN OLD.post_id != NEW.post_id
                BEGIN
                    UPDATE main_post
                    SET comments_count = comments_count - 1
                    WHERE id = OLD.post_id;

                    UPDATE main_post
                    SET comments_count = comments_count + 1
                    WHERE id = NEW.post_id;
                END;
            """,
            reverse_sql="DROP TRIGGER IF EXISTS comments_count_update;",
        ),
    ]