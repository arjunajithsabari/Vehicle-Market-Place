USE autovault;

-- Add image_path column if it doesn't exist
ALTER TABLE vehicles ADD COLUMN image_path VARCHAR(255) AFTER emoji;

-- Also update the duplicate vehicles in seed data by keeping only the first one
-- (optional - only if you want to remove duplicates)
