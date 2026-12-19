-- TalkTrans Supabase PostgreSQL Schema, RLS Policies, and Private Storage Setup
-- Run this script once in your Supabase Dashboard -> SQL Editor.

-- 1. Recordings metadata & transcription table
CREATE TABLE IF NOT EXISTS public.recordings (
    id TEXT PRIMARY KEY,
    user_id UUID NOT NULL REFERENCES auth.users(id) ON DELETE CASCADE,
    title TEXT NOT NULL,
    audio_filename TEXT NOT NULL,
    audio_path TEXT NOT NULL,
    codemix_transcript TEXT,
    english_translation TEXT,
    edited_codemix_transcript TEXT,
    edited_english_translation TEXT,
    translation_source TEXT NOT NULL DEFAULT 'auto_api',
    duration_seconds DOUBLE PRECISION,
    processing_time DOUBLE PRECISION,
    status TEXT NOT NULL DEFAULT 'completed',
    error_message TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ
);

CREATE INDEX IF NOT EXISTS idx_recordings_user_created_at
    ON public.recordings (user_id, created_at DESC);

-- 2. Grant table access to authenticated role and enforce strict Row Level Security
GRANT USAGE ON SCHEMA public TO authenticated;
REVOKE ALL ON TABLE public.recordings FROM anon;
GRANT SELECT, INSERT, UPDATE, DELETE ON TABLE public.recordings TO authenticated;

ALTER TABLE public.recordings ENABLE ROW LEVEL SECURITY;

DROP POLICY IF EXISTS "Users can view their own recordings" ON public.recordings;
CREATE POLICY "Users can view their own recordings"
    ON public.recordings
    FOR SELECT
    TO authenticated
    USING ((SELECT auth.uid()) = user_id);

DROP POLICY IF EXISTS "Users can insert their own recordings" ON public.recordings;
CREATE POLICY "Users can insert their own recordings"
    ON public.recordings
    FOR INSERT
    TO authenticated
    WITH CHECK ((SELECT auth.uid()) = user_id);

DROP POLICY IF EXISTS "Users can update their own recordings" ON public.recordings;
CREATE POLICY "Users can update their own recordings"
    ON public.recordings
    FOR UPDATE
    TO authenticated
    USING ((SELECT auth.uid()) = user_id)
    WITH CHECK ((SELECT auth.uid()) = user_id);

DROP POLICY IF EXISTS "Users can delete their own recordings" ON public.recordings;
CREATE POLICY "Users can delete their own recordings"
    ON public.recordings
    FOR DELETE
    TO authenticated
    USING ((SELECT auth.uid()) = user_id);

-- 3. Private Storage bucket for audio files
INSERT INTO storage.buckets (id, name, public, file_size_limit, allowed_mime_types)
VALUES (
    'talktrans-audio',
    'talktrans-audio',
    false,
    15728640,
    ARRAY[
        'audio/wav',
        'audio/x-wav',
        'audio/mpeg',
        'audio/mp3',
        'audio/mp4',
        'audio/x-m4a',
        'audio/webm',
        'audio/ogg',
        'audio/flac',
        'application/octet-stream'
    ]
)
ON CONFLICT (id) DO UPDATE
SET
    public = false,
    file_size_limit = EXCLUDED.file_size_limit,
    allowed_mime_types = EXCLUDED.allowed_mime_types;

-- 4. Storage RLS policies: users can only access objects inside their own <user_id>/ folder
DROP POLICY IF EXISTS "Users can read their own audio files" ON storage.objects;
CREATE POLICY "Users can read their own audio files"
    ON storage.objects
    FOR SELECT
    TO authenticated
    USING (
        bucket_id = 'talktrans-audio'
        AND (storage.foldername(name))[1] = (SELECT auth.uid())::text
    );

DROP POLICY IF EXISTS "Users can upload their own audio files" ON storage.objects;
CREATE POLICY "Users can upload their own audio files"
    ON storage.objects
    FOR INSERT
    TO authenticated
    WITH CHECK (
        bucket_id = 'talktrans-audio'
        AND (storage.foldername(name))[1] = (SELECT auth.uid())::text
    );

DROP POLICY IF EXISTS "Users can update their own audio files" ON storage.objects;
CREATE POLICY "Users can update their own audio files"
    ON storage.objects
    FOR UPDATE
    TO authenticated
    USING (
        bucket_id = 'talktrans-audio'
        AND (storage.foldername(name))[1] = (SELECT auth.uid())::text
    )
    WITH CHECK (
        bucket_id = 'talktrans-audio'
        AND (storage.foldername(name))[1] = (SELECT auth.uid())::text
    );

DROP POLICY IF EXISTS "Users can delete their own audio files" ON storage.objects;
CREATE POLICY "Users can delete their own audio files"
    ON storage.objects
    FOR DELETE
    TO authenticated
    USING (
        bucket_id = 'talktrans-audio'
        AND (storage.foldername(name))[1] = (SELECT auth.uid())::text
    );
