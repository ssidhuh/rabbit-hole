# Rabbit Hole database (PostgreSQL)

`schema.sql` creates all 13 tables used by the app (generated from `models.py`).

## Create the database from the schema

```bash
createdb rabbit_hole
psql -d rabbit_hole -f database/schema.sql
```

## Export the content data from your own database

Topics, articles and their research sources can be exported as sample data.
Personal tables (users, saved articles, notes, journeys, history) are left out
on purpose, because this repository is public and they contain e-mail
addresses and password hashes.

```bash
pg_dump --data-only --column-inserts \
  -t topics -t topic_connections -t articles \
  -t research_sources -t article_sources \
  -d rabbit_hole > database/sample_data.sql
```

Load it into a fresh database after `schema.sql`:

```bash
psql -d rabbit_hole -f database/sample_data.sql
```

## Tables and relationships

| Table | Links to |
|-------|----------|
| users | – |
| topics | – |
| topic_connections | topics (twice: topic and connected topic) |
| articles | topics |
| research_sources | – |
| article_sources | articles, research_sources (many-to-many) |
| saved_articles | users, articles (many-to-many) |
| annotations | users, articles |
| journeys | users |
| journey_steps | journeys, topics or articles |
| topic_visits | users, topics |
| article_visits | users, articles |
| search_history | users |
