SELECT 'CREATE DATABASE temporal OWNER app'
WHERE NOT EXISTS (
    SELECT FROM pg_database WHERE datname = 'temporal'
)\gexec
