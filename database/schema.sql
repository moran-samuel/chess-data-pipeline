CREATE TABLE IF NOT EXISTS games (
    id SERIAL PRIMARY KEY,

    player TEXT NOT NULL,
    opponent TEXT NOT NULL,

    result TEXT CHECK (result IN ('win', 'loss', 'draw', 'unknown')),
    color TEXT CHECK (color IN ('white', 'black')),

    player_rating INT,
    opponent_rating INT,

    time_control TEXT,

    date TIMESTAMP,

    time_played INT,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT unique_game UNIQUE (player, opponent, date)
);

-- indexes for performance
CREATE INDEX IF NOT EXISTS idx_player ON games(player);
CREATE INDEX IF NOT EXISTS idx_date ON games(date);
CREATE INDEX IF NOT EXISTS idx_player_date ON games(player, date);
