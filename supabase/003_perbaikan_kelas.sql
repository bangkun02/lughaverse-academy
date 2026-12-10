-- =====================================================================
-- 003: Perbaikan error "infinite recursion detected in policy" pada tabel kelas
--
-- Penyebab: aturan baca (RLS) tabel classes memeriksa class_members, dan aturan baca
-- class_members memeriksa classes. Postgres menolak aturan yang saling memanggil, sehingga
-- semua halaman yang membaca kelas (Kelola Akun, Kelas Saya, Kelas siswa) gagal.
--
-- Perbaikan: pemeriksaan "anggota kelas" dan "guru kelas" dipindah ke fungsi security definer
-- (fungsi ini membaca tabel tanpa memicu RLS lagi), lalu kedua aturan dibuat ulang.
--
-- Cara menjalankan: Supabase → SQL Editor → New query → tempel seluruh isi file ini → Run.
-- Aman dijalankan lebih dari sekali.
-- =====================================================================

-- true jika pengguna yang login adalah anggota kelas tersebut
create or replace function public.is_class_member(p_class bigint)
returns boolean
language sql stable security definer set search_path = ''
as $$
  select exists (
    select 1 from public.class_members m
    where m.class_id = p_class and m.student_id = auth.uid()
  )
$$;

-- true jika pengguna yang login adalah guru pemilik kelas tersebut
create or replace function public.teaches_class(p_class bigint)
returns boolean
language sql stable security definer set search_path = ''
as $$
  select exists (
    select 1 from public.classes c
    where c.id = p_class and c.teacher_id = auth.uid()
  )
$$;

grant execute on function public.is_class_member(bigint) to authenticated;
grant execute on function public.teaches_class(bigint) to authenticated;

drop policy if exists "kelas: guru, anggota, atau admin dapat melihat" on public.classes;
create policy "kelas: guru, anggota, atau admin dapat melihat"
  on public.classes for select to authenticated
  using (teacher_id = auth.uid() or public.is_admin() or public.is_class_member(id));

drop policy if exists "anggota kelas: lihat diri sendiri, kelas yang diajar, atau admin" on public.class_members;
create policy "anggota kelas: lihat diri sendiri, kelas yang diajar, atau admin"
  on public.class_members for select to authenticated
  using (student_id = auth.uid() or public.is_admin() or public.teaches_class(class_id));

drop policy if exists "anggota kelas: guru mengeluarkan siswa dari kelasnya" on public.class_members;
create policy "anggota kelas: guru mengeluarkan siswa dari kelasnya"
  on public.class_members for delete to authenticated
  using (public.teaches_class(class_id));
