"""initial migration

Revision ID: 001_initial
Revises:
Create Date: 2024-01-01 00:00:00
"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa

revision: str = '001_initial'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table('users',
        sa.Column('id', sa.Integer(), primary_key=True, index=True),
        sa.Column('email', sa.String(255), unique=True, index=True, nullable=False),
        sa.Column('username', sa.String(100), unique=True, index=True, nullable=False),
        sa.Column('hashed_password', sa.String(255), nullable=False),
        sa.Column('full_name', sa.String(255), nullable=True),
        sa.Column('is_active', sa.Boolean(), default=True),
        sa.Column('is_admin', sa.Boolean(), default=False),
        sa.Column('timezone', sa.String(50), default='UTC'),
        sa.Column('language', sa.String(10), default='en'),
        sa.Column('theme', sa.String(20), default='dark'),
        sa.Column('currency', sa.String(10), default='USD'),
        sa.Column('notifications_enabled', sa.Boolean(), default=True),
        sa.Column('settings', sa.JSON(), default=dict),
        sa.Column('created_at', sa.DateTime(), default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(), default=sa.func.now()),
    )

    op.create_table('news_articles',
        sa.Column('id', sa.Integer(), primary_key=True, index=True),
        sa.Column('title', sa.String(500), nullable=False, index=True),
        sa.Column('summary', sa.Text(), nullable=True),
        sa.Column('content', sa.Text(), nullable=True),
        sa.Column('url', sa.String(767), unique=True, nullable=False),
        sa.Column('source', sa.String(100), nullable=False, index=True),
        sa.Column('author', sa.String(255), nullable=True),
        sa.Column('image_url', sa.String(1000), nullable=True),
        sa.Column('category', sa.String(50), nullable=True, index=True),
        sa.Column('tags', sa.JSON(), default=list),
        sa.Column('sentiment_score', sa.Float(), nullable=True),
        sa.Column('sentiment_label', sa.String(20), nullable=True),
        sa.Column('gold_impact', sa.String(20), nullable=True),
        sa.Column('gold_impact_score', sa.Float(), nullable=True),
        sa.Column('impact_reasoning', sa.Text(), nullable=True),
        sa.Column('immediate_impact', sa.String(20), nullable=True),
        sa.Column('short_term_impact', sa.String(20), nullable=True),
        sa.Column('long_term_impact', sa.String(20), nullable=True),
        sa.Column('importance', sa.Integer(), default=0),
        sa.Column('is_breaking', sa.Boolean(), default=False),
        sa.Column('published_at', sa.DateTime(), nullable=True, index=True),
        sa.Column('fetched_at', sa.DateTime(), default=sa.func.now()),
        sa.Column('analyzed_at', sa.DateTime(), nullable=True),
    )

    op.create_table('market_data',
        sa.Column('id', sa.Integer(), primary_key=True, index=True),
        sa.Column('symbol', sa.String(20), nullable=False, index=True),
        sa.Column('name', sa.String(100), nullable=True),
        sa.Column('category', sa.String(50), nullable=False, index=True),
        sa.Column('current_price', sa.Float(), nullable=True),
        sa.Column('open_price', sa.Float(), nullable=True),
        sa.Column('high_price', sa.Float(), nullable=True),
        sa.Column('low_price', sa.Float(), nullable=True),
        sa.Column('close_price', sa.Float(), nullable=True),
        sa.Column('previous_close', sa.Float(), nullable=True),
        sa.Column('daily_change', sa.Float(), nullable=True),
        sa.Column('daily_change_percent', sa.Float(), nullable=True),
        sa.Column('weekly_change', sa.Float(), nullable=True),
        sa.Column('monthly_change', sa.Float(), nullable=True),
        sa.Column('volume', sa.Float(), nullable=True),
        sa.Column('market_cap', sa.Float(), nullable=True),
        sa.Column('bid', sa.Float(), nullable=True),
        sa.Column('ask', sa.Float(), nullable=True),
        sa.Column('spread', sa.Float(), nullable=True),
        sa.Column('atr_14', sa.Float(), nullable=True),
        sa.Column('volatility', sa.Float(), nullable=True),
        sa.Column('extra_data', sa.JSON(), default=dict),
        sa.Column('timestamp', sa.DateTime(), default=sa.func.now(), index=True),
    )

    op.create_table('price_history',
        sa.Column('id', sa.Integer(), primary_key=True, index=True),
        sa.Column('symbol', sa.String(20), nullable=False, index=True),
        sa.Column('interval', sa.String(10), nullable=False, default='1h'),
        sa.Column('open_price', sa.Float(), nullable=False),
        sa.Column('high_price', sa.Float(), nullable=False),
        sa.Column('low_price', sa.Float(), nullable=False),
        sa.Column('close_price', sa.Float(), nullable=False),
        sa.Column('volume', sa.Float(), default=0),
        sa.Column('timestamp', sa.DateTime(), nullable=False, index=True),
    )

    op.create_table('economic_calendar',
        sa.Column('id', sa.Integer(), primary_key=True, index=True),
        sa.Column('event_name', sa.String(255), nullable=False, index=True),
        sa.Column('country', sa.String(50), nullable=False, index=True),
        sa.Column('currency', sa.String(10), nullable=False),
        sa.Column('date', sa.DateTime(), nullable=False, index=True),
        sa.Column('time_str', sa.String(10), nullable=True),
        sa.Column('importance', sa.Integer(), default=1),
        sa.Column('category', sa.String(50), nullable=True),
        sa.Column('forecast', sa.String(50), nullable=True),
        sa.Column('previous', sa.String(50), nullable=True),
        sa.Column('actual', sa.String(50), nullable=True),
        sa.Column('impact_description', sa.Text(), nullable=True),
        sa.Column('expected_impact_on_gold', sa.String(20), nullable=True),
        sa.Column('source', sa.String(100), nullable=True),
        sa.Column('extra_data', sa.JSON(), default=dict),
        sa.Column('created_at', sa.DateTime(), default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(), default=sa.func.now()),
    )

    op.create_table('ai_analyses',
        sa.Column('id', sa.Integer(), primary_key=True, index=True),
        sa.Column('analysis_type', sa.String(50), nullable=False, index=True),
        sa.Column('symbol', sa.String(20), nullable=True, index=True),
        sa.Column('headline', sa.String(500), nullable=True),
        sa.Column('summary', sa.Text(), nullable=True),
        sa.Column('detailed_analysis', sa.Text(), nullable=True),
        sa.Column('bullish_score', sa.Float(), nullable=True),
        sa.Column('bearish_score', sa.Float(), nullable=True),
        sa.Column('confidence_score', sa.Float(), nullable=True),
        sa.Column('risk_score', sa.Float(), nullable=True),
        sa.Column('probability_score', sa.Float(), nullable=True),
        sa.Column('direction', sa.String(20), nullable=True),
        sa.Column('short_term_outlook', sa.Text(), nullable=True),
        sa.Column('medium_term_outlook', sa.Text(), nullable=True),
        sa.Column('long_term_outlook', sa.Text(), nullable=True),
        sa.Column('key_factors', sa.JSON(), default=list),
        sa.Column('scenarios', sa.JSON(), default=dict),
        sa.Column('metadata_extra', sa.JSON(), default=dict),
        sa.Column('model_used', sa.String(100), nullable=True),
        sa.Column('created_at', sa.DateTime(), default=sa.func.now(), index=True),
    )

    op.create_table('alerts',
        sa.Column('id', sa.Integer(), primary_key=True, index=True),
        sa.Column('user_id', sa.Integer(), sa.ForeignKey('users.id'), nullable=False),
        sa.Column('alert_type', sa.String(50), nullable=False, index=True),
        sa.Column('title', sa.String(255), nullable=False),
        sa.Column('message', sa.Text(), nullable=True),
        sa.Column('severity', sa.String(20), default='info'),
        sa.Column('symbol', sa.String(20), nullable=True),
        sa.Column('is_read', sa.Boolean(), default=False),
        sa.Column('is_dismissed', sa.Boolean(), default=False),
        sa.Column('action_url', sa.String(500), nullable=True),
        sa.Column('metadata_extra', sa.JSON(), default=dict),
        sa.Column('created_at', sa.DateTime(), default=sa.func.now(), index=True),
    )

    op.create_table('sentiment_data',
        sa.Column('id', sa.Integer(), primary_key=True, index=True),
        sa.Column('date', sa.DateTime(), nullable=False, index=True),
        sa.Column('fear_greed_index', sa.Float(), nullable=True),
        sa.Column('fear_greed_label', sa.String(20), nullable=True),
        sa.Column('bullish_percent', sa.Float(), nullable=True),
        sa.Column('bearish_percent', sa.Float(), nullable=True),
        sa.Column('neutral_percent', sa.Float(), nullable=True),
        sa.Column('news_sentiment', sa.Float(), nullable=True),
        sa.Column('social_sentiment', sa.Float(), nullable=True),
        sa.Column('institutional_sentiment', sa.Float(), nullable=True),
        sa.Column('overall_score', sa.Float(), nullable=True),
        sa.Column('extra_data', sa.JSON(), default=dict),
    )

    op.create_table('watchlists',
        sa.Column('id', sa.Integer(), primary_key=True, index=True),
        sa.Column('user_id', sa.Integer(), sa.ForeignKey('users.id'), nullable=False),
        sa.Column('name', sa.String(100), nullable=False),
        sa.Column('symbols', sa.JSON(), default=list),
        sa.Column('created_at', sa.DateTime(), default=sa.func.now()),
    )

    op.create_table('bookmarks',
        sa.Column('id', sa.Integer(), primary_key=True, index=True),
        sa.Column('user_id', sa.Integer(), sa.ForeignKey('users.id'), nullable=False),
        sa.Column('article_id', sa.Integer(), nullable=True),
        sa.Column('analysis_id', sa.Integer(), nullable=True),
        sa.Column('title', sa.String(500), nullable=True),
        sa.Column('url', sa.String(1000), nullable=True),
        sa.Column('notes', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(), default=sa.func.now()),
    )

    op.create_table('system_logs',
        sa.Column('id', sa.Integer(), primary_key=True, index=True),
        sa.Column('level', sa.String(20), nullable=False),
        sa.Column('source', sa.String(100), nullable=False),
        sa.Column('message', sa.Text(), nullable=False),
        sa.Column('details', sa.JSON(), default=dict),
        sa.Column('created_at', sa.DateTime(), default=sa.func.now(), index=True),
    )


def downgrade() -> None:
    op.drop_table('system_logs')
    op.drop_table('bookmarks')
    op.drop_table('watchlists')
    op.drop_table('sentiment_data')
    op.drop_table('alerts')
    op.drop_table('ai_analyses')
    op.drop_table('economic_calendar')
    op.drop_table('price_history')
    op.drop_table('market_data')
    op.drop_table('news_articles')
    op.drop_table('users')
