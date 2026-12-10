-- =====================================================================
-- Lughaverse Academy — skema database Supabase
-- Cara pakai: Supabase Dashboard → SQL Editor → tempel seluruh file → Run.
-- Isi materi & soal TIDAK disimpan di sini; ada di folder content/ (YAML).
-- Database hanya menyimpan data pengguna, kelas, nilai, dan jurnal.
-- =====================================================================

-- ---------------------------------------------------------------------
-- 1. TABEL
-- ---------------------------------------------------------------------

-- Profil setiap akun (1 baris per akun Supabase Auth)
create table public.profiles (
  id               uuid primary key references auth.users (id) on delete cascade,
  full_name        text not null,
  role             text not null default 'siswa'
                   check (role in ('siswa', 'guru_menunggu', 'guru', 'admin')),
  character        text check (character in ('hasan', 'nisa')),
  xp               integer not null default 0 check (xp >= 0),
  dinar            integer not null default 0 check (dinar >= 0),
  current_streak   integer not null default 0,
  longest_streak   integer not null default 0,
  last_active_date date,                        -- tanggal WIB aktivitas terakhir
  created_at       timestamptz not null default now()
);

-- Pengajuan akses guru (disetujui/ditolak oleh admin)
create table public.teacher_requests (
  id          bigint generated always as identity primary key,
  user_id     uuid not null references public.profiles (id) on delete cascade,
  email       text,                              -- untuk email hasil persetujuan ke guru
  school_name text,
  note        text,
  status      text not null default 'menunggu'
              check (status in ('menunggu', 'disetujui', 'ditolak')),
  reviewed_by uuid references public.profiles (id),
  reviewed_at timestamptz,
  review_note text,                              -- alasan penolakan (opsional), ikut dikirim ke guru
  created_at  timestamptz not null default now()
);

-- Kelas milik guru; siswa bergabung memakai kode kelas
create table public.classes (
  id         bigint generated always as identity primary key,
  name       text not null,
  teacher_id uuid not null references public.profiles (id) on delete cascade,
  join_code  text not null unique
             default upper(substr(md5(gen_random_uuid()::text), 1, 6)),
  created_at timestamptz not null default now()
);

create table public.class_members (
  class_id   bigint not null references public.classes (id) on delete cascade,
  student_id uuid   not null references public.profiles (id) on delete cascade,
  joined_at  timestamptz not null default now(),
  primary key (class_id, student_id)
);

-- Satu baris per latihan yang diselesaikan siswa
create table public.attempts (
  id           bigint generated always as identity primary key,
  student_id   uuid not null references public.profiles (id) on delete cascade,
  world_id     smallint not null check (world_id between 1 and 6),
  activity_id  text not null,                   -- id dari file konten, mis. 'w01-istima-01'
  maharah      text not null check (maharah in ('istima', 'kalam', 'qiraah', 'kitabah')),
  score        numeric(5, 2) not null,           -- 0–100
  max_score    numeric(5, 2) not null default 100,
  answers      jsonb not null default '{}'::jsonb,
  xp_earned    integer not null default 0,
  dinar_earned integer not null default 0,
  completed_at timestamptz not null default now()
);
create index attempts_student_world_idx on public.attempts (student_id, world_id);

-- Rekaman kalam dan hasil penilaian AI (nilai AI = nilai final)
create table public.kalam_submissions (
  id            bigint generated always as identity primary key,
  attempt_id    bigint references public.attempts (id) on delete cascade,
  student_id    uuid not null references public.profiles (id) on delete cascade,
  activity_id   text not null,
  question_id   text not null,
  audio_path    text not null,                  -- path di bucket 'rekaman-kalam'
  transcript    text,                           -- hasil speech-to-text
  rubric_scores jsonb,                          -- mis. {"isi": 3, "kosakata": 4, ...}
  total_score   numeric(5, 2),                  -- 0–100
  feedback      text,                           -- umpan balik AI untuk siswa
  stt_model     text,
  ai_model      text,
  status        text not null default 'diproses'
                check (status in ('diproses', 'dinilai', 'gagal')),
  error_message text,
  created_at    timestamptz not null default now(),
  graded_at     timestamptz
);
create index kalam_student_idx on public.kalam_submissions (student_id, created_at desc);

-- Jurnal belajar sekaligus catatan perolehan XP & Dinar
create table public.activity_log (
  id          bigint generated always as identity primary key,
  student_id  uuid not null references public.profiles (id) on delete cascade,
  kind        text not null check (kind in
              ('materi', 'latihan', 'kalam', 'minigame', 'naik_level', 'karakter')),
  ref_id      text,                             -- id materi/latihan/mini-game
  title       text not null,                    -- teks yang tampil di jurnal
  xp_delta    integer not null default 0,
  dinar_delta integer not null default 0,
  detail      jsonb not null default '{}'::jsonb,
  created_at  timestamptz not null default now()
);
create index activity_log_student_idx on public.activity_log (student_id, created_at desc);

-- ---------------------------------------------------------------------
-- 2. FUNGSI BANTU UNTUK ATURAN AKSES
-- ---------------------------------------------------------------------

create function public.my_role()
returns text
language sql stable security definer set search_path = ''
as $$
  select role from public.profiles where id = auth.uid()
$$;

create function public.is_admin()
returns boolean
language sql stable security definer set search_path = ''
as $$
  select coalesce((select role = 'admin' from public.profiles where id = auth.uid()), false)
$$;

-- Pemeriksaan kelas dibuat sebagai fungsi security definer agar aturan RLS classes dan
-- class_members tidak saling memanggil (Postgres menolaknya: "infinite recursion detected").
create function public.is_class_member(p_class bigint)
returns boolean
language sql stable security definer set search_path = ''
as $$
  select exists (
    select 1 from public.class_members m
    where m.class_id = p_class and m.student_id = auth.uid()
  )
$$;

create function public.teaches_class(p_class bigint)
returns boolean
language sql stable security definer set search_path = ''
as $$
  select exists (
    select 1 from public.classes c
    where c.id = p_class and c.teacher_id = auth.uid()
  )
$$;

-- true jika pengguna yang login adalah guru dari siswa tersebut
create function public.teaches_student(p_student uuid)
returns boolean
language sql stable security definer set search_path = ''
as $$
  select exists (
    select 1
    from public.class_members m
    join public.classes c on c.id = m.class_id
    where m.student_id = p_student
      and c.teacher_id = auth.uid()
  )
$$;

-- ---------------------------------------------------------------------
-- 3. PENDAFTARAN AKUN → PROFIL OTOMATIS
--    Saat daftar, aplikasi mengirim metadata: full_name, role ('siswa' / 'guru'),
--    dan untuk guru: school_name, note. Role 'admin' tidak bisa didaftarkan.
-- ---------------------------------------------------------------------

create function public.handle_new_user()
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

create trigger on_auth_user_created
  after insert on auth.users
  for each row execute function public.handle_new_user();

-- ---------------------------------------------------------------------
-- 4. AKSI KHUSUS (dipanggil aplikasi lewat RPC)
-- ---------------------------------------------------------------------

-- Admin menyetujui / menolak pengajuan guru.
-- Mengembalikan id guru; aplikasi lalu mengirim email hasilnya ke guru tersebut.
create function public.review_teacher_request(
  p_request_id bigint,
  p_approve    boolean,
  p_note       text default null
)
returns uuid
language plpgsql security definer set search_path = ''
as $$
declare
  v_user uuid;
begin
  if not public.is_admin() then
    raise exception 'Hanya admin yang dapat meninjau pengajuan guru';
  end if;

  update public.teacher_requests
     set status      = case when p_approve then 'disetujui' else 'ditolak' end,
         reviewed_by = auth.uid(),
         reviewed_at = now(),
         review_note = nullif(trim(p_note), '')
   where id = p_request_id
     and status = 'menunggu'
  returning user_id into v_user;

  if v_user is null then
    raise exception 'Pengajuan tidak ditemukan atau sudah diproses';
  end if;

  if p_approve then
    update public.profiles set role = 'guru' where id = v_user;
  end if;

  return v_user;
end;
$$;

-- Siswa bergabung ke kelas memakai kode kelas
create function public.join_class(p_code text)
returns bigint
language plpgsql security definer set search_path = ''
as $$
declare
  v_class bigint;
begin
  if public.my_role() is distinct from 'siswa' then
    raise exception 'Hanya siswa yang dapat bergabung ke kelas';
  end if;

  select id into v_class
    from public.classes
   where join_code = upper(trim(p_code));

  if v_class is null then
    raise exception 'Kode kelas tidak ditemukan';
  end if;

  insert into public.class_members (class_id, student_id)
  values (v_class, auth.uid())
  on conflict do nothing;

  return v_class;
end;
$$;

-- Mencatat aktivitas: menambah XP & Dinar, memperbarui streak (zona WIB),
-- dan menulis jurnal — semuanya dalam satu transaksi.
-- Hanya bisa dipanggil dari server aplikasi (service role), bukan dari siswa.
create function public.record_activity(
  p_student uuid,
  p_kind    text,
  p_ref     text,
  p_title   text,
  p_xp      integer,
  p_dinar   integer,
  p_detail  jsonb default '{}'::jsonb
)
returns public.profiles
language plpgsql security definer set search_path = ''
as $$
declare
  v_today date := (now() at time zone 'Asia/Jakarta')::date;
  v_p     public.profiles;
begin
  select * into v_p from public.profiles where id = p_student for update;
  if not found then
    raise exception 'Siswa tidak ditemukan';
  end if;

  -- Streak dihitung dari latihan, kalam, atau mini-game (minimal 1 per hari)
  if p_kind in ('latihan', 'kalam', 'minigame')
     and v_p.last_active_date is distinct from v_today then
    v_p.current_streak := case
      when v_p.last_active_date = v_today - 1 then v_p.current_streak + 1
      else 1
    end;
    v_p.longest_streak   := greatest(v_p.longest_streak, v_p.current_streak);
    v_p.last_active_date := v_today;
  end if;

  update public.profiles
     set xp               = xp + greatest(p_xp, 0),
         dinar            = greatest(dinar + p_dinar, 0),
         current_streak   = v_p.current_streak,
         longest_streak   = v_p.longest_streak,
         last_active_date = v_p.last_active_date
   where id = p_student
  returning * into v_p;

  insert into public.activity_log (student_id, kind, ref_id, title, xp_delta, dinar_delta, detail)
  values (p_student, p_kind, p_ref, p_title, greatest(p_xp, 0), p_dinar, p_detail);

  return v_p;
end;
$$;

revoke execute on function public.record_activity(uuid, text, text, text, integer, integer, jsonb)
  from public, anon, authenticated;

-- ---------------------------------------------------------------------
-- 5. ATURAN AKSES (Row Level Security)
--    siswa: hanya datanya sendiri · guru: siswa di kelasnya · admin: semua
-- ---------------------------------------------------------------------

alter table public.profiles          enable row level security;
alter table public.teacher_requests  enable row level security;
alter table public.classes           enable row level security;
alter table public.class_members     enable row level security;
alter table public.attempts          enable row level security;
alter table public.kalam_submissions enable row level security;
alter table public.activity_log      enable row level security;

-- profiles
create policy "profil: lihat milik sendiri, siswa di kelas, atau admin"
  on public.profiles for select to authenticated
  using (id = auth.uid() or public.teaches_student(id) or public.is_admin());

create policy "profil: ubah milik sendiri"
  on public.profiles for update to authenticated
  using (id = auth.uid()) with check (id = auth.uid());

-- Pengguna hanya boleh mengubah nama dan karakter; XP, Dinar, role diubah server
revoke update on public.profiles from authenticated;
grant update (full_name, character) on public.profiles to authenticated;

-- teacher_requests
create policy "pengajuan guru: lihat milik sendiri atau admin"
  on public.teacher_requests for select to authenticated
  using (user_id = auth.uid() or public.is_admin());

-- classes
create policy "kelas: guru, anggota, atau admin dapat melihat"
  on public.classes for select to authenticated
  using (teacher_id = auth.uid() or public.is_admin() or public.is_class_member(id));

create policy "kelas: guru membuat kelasnya sendiri"
  on public.classes for insert to authenticated
  with check (teacher_id = auth.uid() and public.my_role() = 'guru');

create policy "kelas: guru mengubah kelasnya sendiri"
  on public.classes for update to authenticated
  using (teacher_id = auth.uid()) with check (teacher_id = auth.uid());

create policy "kelas: guru menghapus kelasnya sendiri"
  on public.classes for delete to authenticated
  using (teacher_id = auth.uid());

-- class_members (siswa bergabung lewat fungsi join_class)
create policy "anggota kelas: lihat diri sendiri, kelas yang diajar, atau admin"
  on public.class_members for select to authenticated
  using (student_id = auth.uid() or public.is_admin() or public.teaches_class(class_id));

create policy "anggota kelas: guru mengeluarkan siswa dari kelasnya"
  on public.class_members for delete to authenticated
  using (public.teaches_class(class_id));

-- attempts
create policy "latihan: lihat milik sendiri, siswa di kelas, atau admin"
  on public.attempts for select to authenticated
  using (student_id = auth.uid() or public.teaches_student(student_id) or public.is_admin());

create policy "latihan: siswa menyimpan hasilnya sendiri"
  on public.attempts for insert to authenticated
  with check (student_id = auth.uid() and public.my_role() = 'siswa');

-- kalam_submissions (penilaian AI ditulis oleh server dengan service role)
create policy "kalam: lihat milik sendiri, siswa di kelas, atau admin"
  on public.kalam_submissions for select to authenticated
  using (student_id = auth.uid() or public.teaches_student(student_id) or public.is_admin());

create policy "kalam: siswa mengirim rekamannya sendiri"
  on public.kalam_submissions for insert to authenticated
  with check (student_id = auth.uid() and status = 'diproses');

-- activity_log (ditulis hanya lewat record_activity)
create policy "jurnal: lihat milik sendiri, siswa di kelas, atau admin"
  on public.activity_log for select to authenticated
  using (student_id = auth.uid() or public.teaches_student(student_id) or public.is_admin());

-- ---------------------------------------------------------------------
-- 5a. IZIN AKSES TABEL (GRANT)
--     Proyek Supabase baru tidak otomatis memberi izin ke tabel yang dibuat lewat SQL.
--     Tanpa ini muncul error 42501 "permission denied". RLS di atas tetap membatasi barisnya.
-- ---------------------------------------------------------------------

grant usage on schema public to anon, authenticated, service_role;

grant select on table
  public.profiles, public.teacher_requests, public.classes, public.class_members,
  public.attempts, public.kalam_submissions, public.activity_log
to authenticated;

-- anon hanya dipakai untuk mengecek apakah tabel sudah ada; RLS tidak memberi baris apa pun ke anon
grant select on table public.profiles to anon;

grant insert, update, delete on table public.classes to authenticated;
grant delete on table public.class_members to authenticated;
grant insert on table public.attempts, public.kalam_submissions to authenticated;

grant usage, select on all sequences in schema public to authenticated, service_role;
grant all on all tables in schema public to service_role;

grant execute on function public.my_role() to authenticated;
grant execute on function public.is_admin() to authenticated;
grant execute on function public.teaches_student(uuid) to authenticated;
grant execute on function public.is_class_member(bigint) to authenticated;
grant execute on function public.teaches_class(bigint) to authenticated;
grant execute on function public.review_teacher_request(bigint, boolean, text) to authenticated;
grant execute on function public.join_class(text) to authenticated;
grant execute on function public.record_activity(uuid, text, text, text, integer, integer, jsonb)
  to service_role;

-- ---------------------------------------------------------------------
-- 6. PENYIMPANAN FILE (Supabase Storage)
--    media-buku    : audio/video dari buku Kemenag (bisa diputar semua pengguna login)
--    rekaman-kalam : rekaman suara siswa, disimpan di folder <id_siswa>/...
-- ---------------------------------------------------------------------

insert into storage.buckets (id, name, public)
values ('media-buku', 'media-buku', false),
       ('rekaman-kalam', 'rekaman-kalam', false)
on conflict (id) do nothing;

create policy "media buku: semua pengguna login dapat memutar"
  on storage.objects for select to authenticated
  using (bucket_id = 'media-buku');

create policy "rekaman kalam: siswa mengunggah ke foldernya sendiri"
  on storage.objects for insert to authenticated
  with check (bucket_id = 'rekaman-kalam'
              and (storage.foldername(name))[1] = auth.uid()::text);

create policy "rekaman kalam: pemilik, guru kelasnya, atau admin dapat memutar"
  on storage.objects for select to authenticated
  using (
    bucket_id = 'rekaman-kalam'
    and (
      (storage.foldername(name))[1] = auth.uid()::text
      or public.is_admin()
      or exists (
        select 1
        from public.class_members m
        join public.classes c on c.id = m.class_id
        where c.teacher_id = auth.uid()
          and m.student_id::text = (storage.foldername(name))[1]
      )
    )
  );

-- ---------------------------------------------------------------------
-- 7. ADMIN PERTAMA
--    Daftarkan akun biasa lewat aplikasi, lalu jalankan (ganti emailnya):
--
--    update public.profiles set role = 'admin'
--    where id = (select id from auth.users where email = 'email-admin@contoh.com');
-- ---------------------------------------------------------------------
