// Boréale sans gluten — Worker du site.
// Tout le site est statique (public/) ; seul POST /envoyer passe ici :
// le formulaire de contact est envoyé à Phil par Cloudflare (Email Routing),
// en moins d'une seconde. FormSubmit reste en secours (voir js/main.js).

import { EmailMessage } from "cloudflare:email";

const DESTINATION = "phil@borealesansgluten.ca";
const EXPEDITEUR = "formulaire@xn--boralesansgluten-dqb.ca";
const DOMAINE = "xn--boralesansgluten-dqb.ca";
const FORMSUBMIT = "https://formsubmit.co/phil@borealesansgluten.ca";

// Champs du formulaire, dans l'ordre du courriel. Longueurs maximales : un humain n'en écrit pas plus.
const CHAMPS = [
  ["Nom", 200],
  ["Courriel", 254],
  ["Téléphone", 50],
  ["Date souhaitée", 100],
  ["Nombre de convives", 50],
  ["Message", 5000],
];

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (url.pathname === "/envoyer") return envoyer(request, env);
    return env.ASSETS.fetch(request);
  },
};

async function envoyer(request, env) {
  if (request.method !== "POST") return new Response("Méthode non permise", { status: 405, headers: { Allow: "POST" } });
  const json = (request.headers.get("Accept") || "").includes("application/json");
  const repondre = (ok, statut, erreur) => json
    ? Response.json(ok ? { ok: true } : { ok: false, erreur }, { status: statut })
    // Sans JavaScript : retour à la page avec la confirmation, ou secours FormSubmit (307 garde le POST).
    : ok ? Response.redirect(`https://www.${DOMAINE}/contact.html?envoye=1`, 303)
         : new Response(null, { status: 307, headers: { Location: FORMSUBMIT } });

  let donnees;
  try { donnees = await request.formData(); } catch { return repondre(false, 400, "Formulaire illisible"); }

  // Piège à pourriel : un robot remplit le champ caché. On fait comme si tout allait bien.
  if ((donnees.get("_honey") || "").toString().trim()) return repondre(true, 200);

  const valeurs = {};
  for (const [nom, max] of CHAMPS) valeurs[nom] = (donnees.get(nom) || "").toString().trim().slice(0, max);
  if (!valeurs["Nom"] || !valeurs["Message"]) return repondre(false, 400, "Nom et message requis");
  if (!/^[^\s@<>"(),;:]+@[^\s@<>"(),;:]+\.[^\s@<>"(),;:]+$/.test(valeurs["Courriel"])) return repondre(false, 400, "Courriel invalide");

  const corps = CHAMPS.filter(([nom]) => nom !== "Message" && valeurs[nom])
    .map(([nom]) => `${nom} : ${valeurs[nom]}`).join("\n")
    + `\n\nMessage :\n${valeurs["Message"]}\n\n—\nEnvoyé depuis le formulaire de boréalesansgluten.ca. Répondre à ce courriel écrit directement au client.\n`;

  const sujetBrut = (donnees.get("_subject") || "Nouvelle demande de réservation — Boréale sans gluten").toString();
  const sujet = sujetBrut.replace(/[\r\n]+/g, " ").slice(0, 150);
  const nomClient = valeurs["Nom"].replace(/[\r\n"]+/g, " ");

  const mime = [
    `From: ${encoder("Site Boréale sans gluten")} <${EXPEDITEUR}>`,
    `To: <${DESTINATION}>`,
    `Reply-To: ${encoder(nomClient)} <${valeurs["Courriel"]}>`,
    `Subject: ${encoder(sujet)}`,
    `Date: ${new Date().toUTCString()}`,
    `Message-ID: <${crypto.randomUUID()}@${DOMAINE}>`,
    "MIME-Version: 1.0",
    "Content-Type: text/plain; charset=UTF-8",
    "Content-Transfer-Encoding: base64",
    "",
    base64(corps).replace(/.{76}/g, "$&\r\n"),
  ].join("\r\n");

  try {
    await env.COURRIEL.send(new EmailMessage(EXPEDITEUR, DESTINATION, mime));
  } catch (e) {
    console.error("Envoi du formulaire échoué :", e && e.message);
    return repondre(false, 502, "Envoi échoué");
  }
  return repondre(true, 200);
}

// En-tête avec accents (RFC 2047).
function encoder(texte) {
  return /^[\x20-\x7e]*$/.test(texte) ? texte : `=?UTF-8?B?${base64(texte)}?=`;
}

function base64(texte) {
  const octets = new TextEncoder().encode(texte);
  let binaire = "";
  for (const o of octets) binaire += String.fromCharCode(o);
  return btoa(binaire);
}
