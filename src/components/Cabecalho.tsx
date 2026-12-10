import { meta } from "@/lib/dados";

export default function Cabecalho() {
  const partes = meta.nomeCartao.trim().split(/\s+/);
  const prenome = partes[0];
  const nome = partes.slice(1).join(" ");

  return (
    <header
      data-testid="cabecalho"
      className="relative overflow-hidden rounded-3xl border-2 border-google-blue-600 bg-white py-6 pr-6 pl-2.5 shadow-[0_6px_0_0_var(--color-google-blue-700),0_10px_14px_-4px_rgba(26,115,232,0.35),0_18px_36px_-12px_rgba(26,115,232,0.45),inset_0_2px_0_0_rgba(255,255,255,0.9)] transition-shadow duration-200 hover:shadow-[0_8px_0_0_var(--color-google-blue-700),0_14px_20px_-6px_rgba(26,115,232,0.4),0_26px_48px_-16px_rgba(26,115,232,0.5),inset_0_2px_0_0_rgba(255,255,255,0.9)] sm:pr-40 sm:pl-4 lg:pr-44 lg:pl-5"
    >
      <div
        aria-hidden="true"
        className="absolute inset-0 bg-gradient-to-r from-google-blue-50 via-white to-white"
      />
      <div
        aria-hidden="true"
        className="absolute inset-y-0 right-0 hidden w-36 bg-gradient-to-l from-google-blue-100/70 to-transparent sm:block"
      />
      <div
        aria-hidden="true"
        className="absolute inset-y-0 right-3 top-1/2 hidden h-36 w-28 -translate-y-1/2 overflow-hidden rounded-2xl border-2 border-google-blue-300 bg-white shadow-lg sm:block md:h-40 md:w-32"
      >
        <img
          src="/alcides.jpg"
          alt="Alcides Teixeira Neto"
          className="h-full w-full object-cover object-top"
        />
      </div>
      <div className="absolute inset-x-0 top-0 z-10 h-1.5 bg-google-blue-500" />

      <div className="relative flex flex-col items-start gap-2">
        <h1 className="text-2xl leading-tight font-bold text-google-grey-900 md:text-3xl">
          <span className="block">{prenome}</span>{" "}
          <span className="block">{nome}</span>
        </h1>

        <span
          aria-label={`Número ${meta.numero}`}
          className="inline-flex items-center justify-center rounded-lg bg-google-blue-500 px-2.5 py-1 font-sans text-sm font-bold whitespace-nowrap text-white shadow-[0_3px_0_0_var(--color-google-blue-700)]"
        >
          {meta.numero}
        </span>

        <span className="inline-block text-sm font-bold whitespace-nowrap text-google-blue-700">
          <span>{meta.cargo}</span> - <span>{meta.ano}</span>
        </span>

        <span className="text-sm font-semibold whitespace-nowrap text-google-blue-700">
          <span>{meta.partido}</span> <span>{meta.situacao}</span>
        </span>
      </div>
    </header>
  );
}
