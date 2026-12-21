import React, { ChangeEvent, FormEvent, useState } from "react";

export interface ManagerProfileDraft {
  name: string;
  age: number;
  image: File | null;
  imagePreview: string | null;
}

interface ManagerSetupProps {
  onBack: () => void;
  onComplete: (profile: ManagerProfileDraft) => Promise<void> | void;
}

const ManagerSetup: React.FC<ManagerSetupProps> = ({ onBack, onComplete }) => {
  const [name, setName] = useState("");
  const [age, setAge] = useState("");
  const [image, setImage] = useState<File | null>(null);
  const [imagePreview, setImagePreview] = useState<string | null>(null);
  const [imageError, setImageError] = useState("");
  const [saving, setSaving] = useState(false);
  const [submitError, setSubmitError] = useState("");

  const onImageChange = (event: ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0] ?? null;
    setImageError("");
    if (!file) {
      setImage(null);
      setImagePreview(null);
      return;
    }
    if (!file.type.startsWith("image/")) {
      setImageError("Choose an image file to use as your manager portrait.");
      event.target.value = "";
      return;
    }
    if (file.size > 5 * 1024 * 1024) {
      setImageError("Please choose an image smaller than 5 MB.");
      event.target.value = "";
      return;
    }
    setImage(file);
    const reader = new FileReader();
    reader.onload = () => setImagePreview(typeof reader.result === "string" ? reader.result : null);
    reader.readAsDataURL(file);
  };

  const submit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    const parsedAge = Number(age);
    if (!name.trim() || !Number.isInteger(parsedAge) || parsedAge < 16 || parsedAge > 100) return;
    setSaving(true);
    setSubmitError("");
    try {
      await onComplete({ name: name.trim(), age: parsedAge, image, imagePreview });
    } catch (reason) {
      setSubmitError(reason instanceof Error ? reason.message : "Unable to save your manager profile.");
      setSaving(false);
    }
  };

  return (
    <main className="relative z-10 flex min-h-screen items-center justify-center overflow-hidden px-5 py-12 text-white">
      <div className="pointer-events-none absolute inset-0 bg-[radial-gradient(ellipse_at_80%_20%,rgba(39,174,112,0.14),transparent_38%),linear-gradient(115deg,rgba(5,12,12,0.97),rgba(7,15,17,0.9)_55%,rgba(4,9,12,0.98))]" />
      <div className="relative mx-auto w-full max-w-5xl">
        <button type="button" onClick={onBack} className="mb-10 inline-flex items-center gap-2 text-sm text-white/50 transition hover:text-white"><span aria-hidden="true">←</span> Back to game mode</button>
        <div className="grid items-start gap-12 lg:grid-cols-[1fr_0.85fr] lg:gap-20">
          <section className="pt-2">
            <p className="mb-5 text-xs font-semibold uppercase tracking-[0.28em] text-emerald-300">Manager career · Step 01</p>
            <h1 className="text-5xl font-semibold leading-[1.05] tracking-tight sm:text-6xl">First, let's<br />meet the manager.</h1>
            <p className="mt-6 max-w-md text-base leading-7 text-white/55">Every great career starts somewhere. Set up your profile before we move on to the next decision.</p>
            <div className="mt-12 hidden items-center gap-3 lg:flex">
              <span className="h-1 w-10 rounded-full bg-emerald-300" />
              <span className="h-1 w-6 rounded-full bg-white/15" />
              <span className="h-1 w-6 rounded-full bg-white/15" />
              <span className="ml-2 text-xs text-white/35">Manager profile</span>
            </div>
          </section>

          <form onSubmit={submit} className="rounded-2xl border border-white/10 bg-white/[0.055] p-6 shadow-2xl shadow-black/20 backdrop-blur-xl sm:p-8">
            <div className="mb-8 flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-white">Your profile</p>
                <p className="mt-1 text-xs text-white/40">The basics. You can build the rest later.</p>
              </div>
              <span className="rounded-full border border-emerald-300/20 bg-emerald-300/10 px-3 py-1 text-[10px] font-semibold uppercase tracking-[0.16em] text-emerald-200">01 / 03</span>
            </div>

            <div className="mb-7 flex items-center gap-5">
              <label className="group relative flex h-24 w-24 shrink-0 cursor-pointer items-center justify-center overflow-hidden rounded-2xl border border-dashed border-white/20 bg-white/[0.04] transition hover:border-emerald-200/60 hover:bg-emerald-200/[0.06]" aria-label="Upload manager portrait">
                {imagePreview ? <img src={imagePreview} alt="Manager portrait preview" className="h-full w-full object-cover" /> : <div className="flex flex-col items-center gap-1 text-white/40"><svg viewBox="0 0 24 24" className="h-7 w-7" fill="none" stroke="currentColor" strokeWidth="1.5"><path d="M12 16V4m-4 4 4-4 4 4"/><path d="M4 15v4a1 1 0 0 0 1 1h14a1 1 0 0 0 1-1v-4"/></svg><span className="text-[10px]">Add photo</span></div>}
                <input type="file" accept="image/*" onChange={onImageChange} className="sr-only" />
              </label>
              <div>
                <p className="text-sm font-medium text-white">Manager portrait</p>
                <p className="mt-1 text-xs leading-5 text-white/40">Upload an image to represent your manager. JPG or PNG, up to 5 MB.</p>
                {image && <button type="button" onClick={() => { setImage(null); setImagePreview(null); }} className="mt-2 text-xs text-emerald-200 hover:text-emerald-100">Remove image</button>}
                {imageError && <p role="alert" className="mt-2 text-xs text-rose-300">{imageError}</p>}
              </div>
            </div>

            <div className="space-y-5">
              <label className="block">
                <span className="mb-2 block text-xs font-medium tracking-wide text-white/65">Manager name</span>
                <input value={name} onChange={(event) => setName(event.target.value)} required maxLength={60} placeholder="e.g. Alex Morgan" className="h-12 w-full rounded-xl border border-white/10 bg-black/20 px-4 text-sm text-white outline-none transition placeholder:text-white/25 focus:border-emerald-300/60 focus:ring-2 focus:ring-emerald-300/10" />
              </label>
              <label className="block">
                <span className="mb-2 block text-xs font-medium tracking-wide text-white/65">Age</span>
                <input type="number" min={16} max={100} step={1} required value={age} placeholder="e.g. 38" onChange={(event) => setAge(event.target.value)} className="h-12 w-full rounded-xl border border-white/10 bg-black/20 px-4 text-sm text-white outline-none transition focus:border-emerald-300/60 focus:ring-2 focus:ring-emerald-300/10" />
                <span className="mt-2 block text-[11px] text-white/30">Age must be between 16 and 100.</span>
              </label>
            </div>

            <button type="submit" disabled={saving || !name.trim() || !Number.isInteger(Number(age)) || Number(age) < 16 || Number(age) > 100} className="mt-8 flex h-12 w-full items-center justify-center gap-2 rounded-xl bg-emerald-300 text-sm font-semibold text-[#07110d] transition hover:bg-emerald-200 disabled:cursor-not-allowed disabled:opacity-35">{saving ? "Creating manager…" : "Continue"} <span aria-hidden="true">→</span></button>
            {submitError && <p role="alert" className="mt-3 text-center text-xs text-rose-300">{submitError}</p>}
            <p className="mt-4 text-center text-[11px] text-white/30">Your manager profile and starting attributes will be saved before club selection.</p>
          </form>
        </div>
      </div>
    </main>
  );
};

export default ManagerSetup;
