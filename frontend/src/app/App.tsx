import { lazy, Suspense } from "react";
import { QueryClientProvider } from "@tanstack/react-query";
import { BrowserRouter, Navigate, Route, Routes, useLocation } from "react-router-dom";
import { ProvedorAvisos } from "@/design-system/componentes/Aviso";
import { Carregando } from "@/design-system/componentes/Painel";
import { PaginaInicial } from "@/features/landing/PaginaInicial";
import { clienteConsultas } from "@/lib/api";
import { VITRINE_ATIVA } from "@/lib/ambiente";
import { funcionalidadeLigada } from "@/lib/funcionalidades";
import { ProvedorSessao } from "@/lib/sessao";

const carregar = <K extends string>(f: () => Promise<Record<K, React.ComponentType>>, nome: K) =>
  lazy(() => f().then((m) => ({ default: m[nome] })));

const Vitrine = carregar(() => import("@/features/vitrine/Vitrine"), "Vitrine");
const Entrar = carregar(() => import("@/features/entrar/Entrar"), "Entrar");
const DetalheAvisoPublico = carregar(() => import("@/features/landing/DetalheAviso"), "DetalheAviso");
const Apresentacao = carregar(
  () => import("@/features/apresentacao/PaginaApresentacao"),
  "PaginaApresentacao",
);
const AppShell = carregar(() => import("./AppShell"), "AppShell");
const Mapa = carregar(() => import("@/features/mapa/TelaMapa"), "TelaMapa");
const Dashboards = carregar(() => import("@/features/dashboards/TelaDashboards"), "TelaDashboards");
const Situacao = carregar(() => import("@/features/situacao/TelaSituacao"), "TelaSituacao");
const Chuva = carregar(() => import("@/features/chuva/TelaChuva"), "TelaChuva");
const Simulador = carregar(() => import("@/features/simulador/TelaSimulador"), "TelaSimulador");
const Acoes = carregar(() => import("@/features/acoes/TelaAcoes"), "TelaAcoes");
const Relatorio = carregar(() => import("@/features/boletim/TelaRelatorio"), "TelaRelatorio");
const Saude = carregar(() => import("@/features/saude/TelaSaude"), "TelaSaude");
const Comunicados = carregar(() => import("@/features/comunicados/ListaComunicados"), "ListaComunicados");
const Comunicado = carregar(() => import("@/features/comunicados/EditorComunicado"), "EditorComunicado");
const NovoComunicado = carregar(() => import("@/features/comunicados/EditorComunicado"), "NovoComunicado");
const Fontes = carregar(() => import("@/features/fontes/TelaFontes"), "TelaFontes");
const Fonte = carregar(() => import("@/features/fontes/DetalheFonte"), "DetalheFonte");
const Admin = carregar(() => import("@/features/admin/TelaAdmin"), "TelaAdmin");
const Conta = carregar(() => import("@/features/entrar/TrocarSenha"), "TelaConta");

/** O endereço antigo /equipe vira /app, mantendo o resto do caminho. */
function RedirecionarEquipe() {
  const l = useLocation();
  return <Navigate to={l.pathname.replace(/^\/equipe/, "/app") + l.search} replace />;
}

/**
 * Telas que saíram do menu levam para a tela nova que ficou com o conteúdo delas, sem 404: Registro do evento virou
 * Ações e o Boletim virou o Relatório executivo, que tem tela própria desde 14/12/2026. A Chuva
 * segue em /app/chuva, com link a partir do Simulador. Endereço desconhecido dentro de /app volta para o Mapa.
 */
function antigas(): [string, string][] {
  return [
    ["painel", "/app/situacao"],
    ["estagios", "/app"],
    ["registro", "/app/acoes"],
    ["boletim", "/app/relatorio"],
    ["acoes/relatorio", "/app/relatorio"],
    ["mapa", "/app"],
    ["avaliacoes/*", "/app"],
    ["avaliacoes", "/app"],
    ["cenarios", "/app/chuva"],
    ["series", "/app/chuva?aba=historico"],
    // comunicados desligados (ADR 0011): o endereço não existe mais; quem tinha o favorito cai na Situação
    ...(funcionalidadeLigada("comunicados")
      ? []
      : ([
          ["comunicados/*", "/app"],
          ["comunicados", "/app"],
        ] as [string, string][])),
  ];
}

export function App() {
  const landing = funcionalidadeLigada("landingPublica");
  const comunicados = funcionalidadeLigada("comunicados");
  return (
    <QueryClientProvider client={clienteConsultas}>
      <ProvedorAvisos>
        <ProvedorSessao>
          <BrowserRouter future={{ v7_startTransition: true, v7_relativeSplatPath: true }}>
            <Suspense fallback={<Carregando />}>
              <Routes>
                <Route path="/apresentacao" element={<Apresentacao />} />
                {landing ? (
                  <>
                    <Route path="/" element={<PaginaInicial />} />
                    <Route path="/avisos/:id" element={<DetalheAvisoPublico />} />
                  </>
                ) : (
                  // sem landing, "/" abre o login (que leva à área da equipe se já houver sessão)
                  <Route path="/" element={<Navigate to="/entrar" replace />} />
                )}
                <Route path="/entrar" element={<Entrar />} />
                <Route path="/app" element={<AppShell />}>
                  <Route index element={<Mapa />} />
                  <Route path="dashboards" element={<Dashboards />} />
                  <Route path="situacao" element={<Situacao />} />
                  <Route path="chuva" element={<Chuva />} />
                  <Route path="simulador" element={<Simulador />} />
                  <Route path="acoes" element={<Acoes />} />
                  <Route path="relatorio" element={<Relatorio />} />
                  <Route path="saude" element={<Saude />} />
                  {antigas().map(([de, para]) => (
                    <Route key={de} path={de} element={<Navigate to={para} replace />} />
                  ))}
                  {comunicados && (
                    <>
                      <Route path="comunicados" element={<Comunicados />} />
                      <Route path="comunicados/novo" element={<NovoComunicado />} />
                      <Route path="comunicados/:id" element={<Comunicado />} />
                    </>
                  )}
                  <Route path="fontes" element={<Fontes />} />
                  <Route path="fontes/:id" element={<Fonte />} />
                  <Route path="admin/*" element={<Admin />} />
                  <Route path="conta" element={<Conta />} />
                  <Route path="*" element={<Navigate to="/app" replace />} />
                </Route>
                <Route path="/equipe/*" element={<RedirecionarEquipe />} />
                {VITRINE_ATIVA && <Route path="/_vitrine" element={<Vitrine />} />}
                <Route path="*" element={landing ? <PaginaInicial /> : <Navigate to="/entrar" replace />} />
              </Routes>
            </Suspense>
          </BrowserRouter>
        </ProvedorSessao>
      </ProvedorAvisos>
    </QueryClientProvider>
  );
}
