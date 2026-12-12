-- Rabbit Hole database schema (PostgreSQL)
-- Generated from models.py (SQLAlchemy). 13 related tables.
-- Usage:  createdb rabbit_hole  &&  psql -d rabbit_hole -f database/schema.sql
-- The Flask app also creates these tables automatically with db.create_all().

CREATE TABLE research_sources (
	id SERIAL NOT NULL, 
	title VARCHAR(500) NOT NULL, 
	url VARCHAR(1500) NOT NULL, 
	provider VARCHAR(100) NOT NULL, 
	doi VARCHAR(255), 
	abstract_or_snippet TEXT, 
	publication_year INTEGER, 
	created_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	PRIMARY KEY (id), 
	UNIQUE (url)
);

CREATE TABLE topics (
	id SERIAL NOT NULL, 
	slug VARCHAR(150) NOT NULL, 
	title VARCHAR(200) NOT NULL, 
	category VARCHAR(100) NOT NULL, 
	summary TEXT NOT NULL, 
	description TEXT, 
	source VARCHAR(200), 
	created_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	PRIMARY KEY (id), 
	UNIQUE (slug)
);

CREATE TABLE users (
	id SERIAL NOT NULL, 
	username VARCHAR(80) NOT NULL, 
	email VARCHAR(255) NOT NULL, 
	password_hash VARCHAR(255), 
	role VARCHAR(20) DEFAULT 'member' NOT NULL, 
	is_verified BOOLEAN DEFAULT true NOT NULL, 
	created_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	PRIMARY KEY (id), 
	UNIQUE (username), 
	UNIQUE (email)
);

CREATE TABLE articles (
	id SERIAL NOT NULL, 
	title VARCHAR(250) NOT NULL, 
	query VARCHAR(500), 
	summary TEXT, 
	content TEXT, 
	source VARCHAR(200), 
	source_url VARCHAR(1000), 
	topic_id INTEGER, 
	created_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	PRIMARY KEY (id), 
	UNIQUE (source_url), 
	FOREIGN KEY(topic_id) REFERENCES topics (id)
);

CREATE INDEX ix_articles_query ON articles (query);

CREATE TABLE journeys (
	id SERIAL NOT NULL, 
	user_id INTEGER NOT NULL, 
	title VARCHAR(200) NOT NULL, 
	description TEXT, 
	created_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	updated_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(user_id) REFERENCES users (id)
);

CREATE TABLE search_history (
	id SERIAL NOT NULL, 
	user_id INTEGER NOT NULL, 
	query VARCHAR(300) NOT NULL, 
	searched_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(user_id) REFERENCES users (id)
);

CREATE TABLE topic_connections (
	id SERIAL NOT NULL, 
	topic_id INTEGER NOT NULL, 
	connected_topic_id INTEGER NOT NULL, 
	relationship_type VARCHAR(100) NOT NULL, 
	created_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	PRIMARY KEY (id), 
	CONSTRAINT unique_topic_connection UNIQUE (topic_id, connected_topic_id), 
	CONSTRAINT different_topics CHECK (topic_id != connected_topic_id), 
	FOREIGN KEY(topic_id) REFERENCES topics (id), 
	FOREIGN KEY(connected_topic_id) REFERENCES topics (id)
);

CREATE TABLE topic_visits (
	id SERIAL NOT NULL, 
	user_id INTEGER NOT NULL, 
	topic_id INTEGER NOT NULL, 
	visited_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(user_id) REFERENCES users (id), 
	FOREIGN KEY(topic_id) REFERENCES topics (id)
);

CREATE TABLE annotations (
	id SERIAL NOT NULL, 
	user_id INTEGER NOT NULL, 
	article_id INTEGER NOT NULL, 
	content TEXT NOT NULL, 
	created_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	updated_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(user_id) REFERENCES users (id), 
	FOREIGN KEY(article_id) REFERENCES articles (id)
);

CREATE TABLE article_sources (
	article_id INTEGER NOT NULL, 
	source_id INTEGER NOT NULL, 
	citation_label VARCHAR(10) NOT NULL, 
	PRIMARY KEY (article_id, source_id), 
	FOREIGN KEY(article_id) REFERENCES articles (id), 
	FOREIGN KEY(source_id) REFERENCES research_sources (id)
);

CREATE TABLE article_visits (
	id SERIAL NOT NULL, 
	user_id INTEGER NOT NULL, 
	article_id INTEGER NOT NULL, 
	visited_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	PRIMARY KEY (id), 
	CONSTRAINT unique_user_article_visit UNIQUE (user_id, article_id), 
	FOREIGN KEY(user_id) REFERENCES users (id), 
	FOREIGN KEY(article_id) REFERENCES articles (id)
);

CREATE TABLE journey_steps (
	id SERIAL NOT NULL, 
	journey_id INTEGER NOT NULL, 
	topic_id INTEGER, 
	article_id INTEGER, 
	position INTEGER NOT NULL, 
	created_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	PRIMARY KEY (id), 
	CONSTRAINT unique_journey_step_position UNIQUE (journey_id, position), 
	CONSTRAINT journey_step_has_one_destination CHECK ((topic_id IS NOT NULL AND article_id IS NULL) OR (topic_id IS NULL AND article_id IS NOT NULL)), 
	FOREIGN KEY(journey_id) REFERENCES journeys (id), 
	FOREIGN KEY(topic_id) REFERENCES topics (id), 
	FOREIGN KEY(article_id) REFERENCES articles (id)
);

CREATE TABLE saved_articles (
	id SERIAL NOT NULL, 
	user_id INTEGER NOT NULL, 
	article_id INTEGER NOT NULL, 
	saved_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	PRIMARY KEY (id), 
	CONSTRAINT unique_user_saved_article UNIQUE (user_id, article_id), 
	FOREIGN KEY(user_id) REFERENCES users (id), 
	FOREIGN KEY(article_id) REFERENCES articles (id)
);
