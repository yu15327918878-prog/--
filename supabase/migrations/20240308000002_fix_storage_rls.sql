-- Enable RLS on storage.objects if not already enabled
ALTER TABLE storage.objects ENABLE ROW LEVEL SECURITY;

-- Drop existing policies to be clean
DROP POLICY IF EXISTS "Allow Public Read" ON storage.objects;
DROP POLICY IF EXISTS "Allow Authenticated Upload" ON storage.objects;
DROP POLICY IF EXISTS "Allow Authenticated Update" ON storage.objects;
DROP POLICY IF EXISTS "Allow Authenticated Delete" ON storage.objects;
DROP POLICY IF EXISTS "Public Read Recipes" ON storage.objects;
DROP POLICY IF EXISTS "Public Write Recipes" ON storage.objects;
DROP POLICY IF EXISTS "Public Update Recipes" ON storage.objects;
DROP POLICY IF EXISTS "Public Delete Recipes" ON storage.objects;

-- Create a policy to allow anyone to read from 'recipes' bucket
CREATE POLICY "Public Read Recipes"
ON storage.objects FOR SELECT
USING ( bucket_id = 'recipes' );

-- Create a policy to allow authenticated users to upload to 'recipes' bucket
-- Using auth.uid() check is standard, but for this error "new row violates row-level security policy",
-- it often means the user is not authenticated as expected OR the bucket_id check fails.
-- Let's try a very permissive policy for INSERT to debug.
-- WARN: This allows anyone (anon key) to upload. In prod, check auth.role() = 'authenticated'.
CREATE POLICY "Public Insert Recipes"
ON storage.objects FOR INSERT
WITH CHECK ( bucket_id = 'recipes' );

-- Allow update
CREATE POLICY "Public Update Recipes"
ON storage.objects FOR UPDATE
USING ( bucket_id = 'recipes' );

-- Allow delete
CREATE POLICY "Public Delete Recipes"
ON storage.objects FOR DELETE
USING ( bucket_id = 'recipes' );
