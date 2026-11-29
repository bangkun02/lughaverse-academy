-- =====================================================================
-- Perbaikan 002: izin akses tabel (error 42501 "permission denied for table profiles")
--
-- Jalankan SEKALI di Supabase → SQL Editor jika schema.sql sudah pernah dijalankan.
-- Aman dijalankan berulang kali. Data yang sudah ada tidak berubah.
--
-- Penyebab: proyek Supabase baru tidak otomatis memberi izin (GRANT) ke peran
-- anon/authenticated untuk tabel yang dibuat lewat SQL. Aturan RLS tetap berlaku,
-- jadi siswa tetap hanya bisa melihat datanya sendiri.
-- =====================================================================

-- 1. Kolom email di pengajuan guru (ditambahkan setelah versi pertama schema.sql)
alter table public.teacher_requests add column if not exists email text;

create or replace function public.handle_new_user()
returns trigger
language plpgsql security definer set search_path = ''
as $$
declare
  requested text := coalesce(new.raw_user_meta_data ->> 'role', 'siswa');
begin
  insert into public.profiles (id, full_name, role)
  values (
    new.id,
    coalesce(nullif(trim(new.raw_user_meta_data ->> 'full_name'), ''), 'Tanpa Nama'),
    case when requested = 'guru' then 'guru_menunggu' else 'siswa' end
  );

  if requested = 'guru' then
    insert into public.teacher_requests (user_id, email, school_name, note)
    values (new.id,
            new.email,
            new.raw_user_meta_data ->> 'school_name',
            new.raw_user_meta_data ->> 'note');
  end if;

  return new;
end;
$$;

-- 2. Izin akses (sama dengan bagian 5a di schema.sql)
grant usage on schema public to anon, authenticated, service_role;

grant select on table
  public.profiles, public.teacher_requests, public.classes, public.class_members,
  public.attempts, public.kalam_submissions, public.activity_log
to authenticated;

-- anon hanya dipakai untuk mengecek apakah tabel sudah ada; RLS tidak memberi baris apa pun ke anon
grant select on table public.profiles to anon;

revoke update on public.profiles from authenticated;
grant update (full_name, character) on public.profiles to authenticated;

grant insert, update, delete on table public.classes to authenticated;
grant delete on table public.class_members to authenticated;
grant insert on table public.attempts, public.kalam_submissions to authenticated;

grant usage, select on all sequences in schema public to authenticated, service_role;
grant all on all tables in schema public to service_role;

grant execute on function public.my_role() to authenticated;
grant execute on function public.is_admin() to authenticated;
grant execute on function public.teaches_student(uuid) to authenticated;
grant execute on function public.review_teacher_request(bigint, boolean, text) to authenticated;
grant execute on function public.join_class(text) to authenticated;

revoke execute on function public.record_activity(uuid, text, text, text, integer, integer, jsonb)
  from public, anon, authenticated;
grant execute on function public.record_activity(uuid, text, text, text, integer, integer, jsonb)
  to service_role;
