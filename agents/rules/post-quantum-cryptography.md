# Post-quantum cryptography

Start planning the transition to post-quantum cryptography (PQC) now. Treat it
as scheduled engineering work. Prioritize data that must remain confidential
for years and systems that take a long time to update. Migration urgency alone
does not mean a system has been compromised.

- **New projects.** Identify where the project controls key exchange, encryption
  keys or digital signatures. Where the protocol and supported clients permit,
  prefer a maintained implementation of a standardized PQC or hybrid option.
  If the project has no such decisions to make, record that finding and avoid
  adding cryptographic infrastructure.
- **Existing systems.** Check whether the current library, runtime or tool
  offers a compatible upgrade or configuration change first. Test it with
  supported peers and existing data. If migration needs a larger change, assign
  an owner and a target milestone based on exposure and upgrade lead time.
- **Project boundaries.** Focus changes on code, dependencies and architecture
  the project controls. Use established standards and libraries. Do not design
  custom algorithms or combine protocols yourself. If a hosting, identity or
  signing provider lacks support, record the gap as technical debt and a security
  concern. Note the affected feature, risk, available mitigation and when to
  reassess. Keep provider implementation work outside the project.

Prioritize exposed and widely shared services. Prefer Transport Layer Security (TLS) 1.3 where supported
and verify negotiated key exchange separately. Restrict access to systems that
cannot upgrade and monitor residual weak cryptography while migration is pending.

The supplied December 2026 copy of the National Security Agency (NSA) advisory [Immediate Actions to Push Toward Post-Quantum](https://media.defense.gov/2026/Dec/01/2004039413/-1/-1/0/CSA_Immediate_Actions_Push_Toward_PQC.PDF)
([supplied Portable Document Format (PDF)](../../docs/security/CSA_Immediate_Actions_Push_Toward_PQC.pdf), pp. 1-4; United States federal government public-domain advisory under 17 U.S.C. § 105)
describes these priorities. The hosted copy could not be verified independently. Its Commercial National Security Algorithm Suite (CNSA) 2.0 profile applies to national security
systems. The monthly cadence below is project policy. See [National Institute of Standards and Technology (NIST) PQC standards](https://csrc.nist.gov/projects/post-quantum-cryptography).

Look for Module-Lattice-Based Key-Encapsulation Mechanism (ML-KEM, Federal Information Processing Standards (FIPS) 203) for key establishment and Module-Lattice-Based Digital Signature Algorithm (ML-DSA, FIPS 204)
for signatures. For hybrid TLS, check peer support for the `X25519MLKEM768` hybrid key exchange.
Pre-standard drafts are not interchangeable with final standards.

## Technologies to prioritize now

| Priority | Where to look | What to do |
| --- | --- | --- |
| Fix current weaknesses promptly | Hypertext Transfer Protocol Secure (HTTPS) endpoints, Application Programming Interface (API) gateways, mail servers and older appliances accepting TLS 1.0/1.1, Rivest Cipher 4 (RC4) or Message-Digest Algorithm 5 (MD5) / Secure Hash Algorithm 1 (SHA-1) handshake signatures | Disable obsolete options and verify supported clients still connect securely. Track incompatible devices and their replacement dates. |
| Protect long-lived traffic now | HTTPS/TLS, Secure Shell (SSH) / SSH File Transfer Protocol (SFTP), Virtual Private Networks (VPNs) and messaging carrying sensitive records using classical-only Diffie-Hellman (DH) or Elliptic-Curve Diffie-Hellman (ECDH), including Curve25519 (`X25519`), or older Rivest-Shamir-Adleman (RSA) key transport | An observer could retain encrypted traffic today for future decryption. Prioritize medical, financial, identity and other long-lived confidential data. Check the negotiated exchange and evaluate supported hybrid key establishment. |
| Review retained ciphertext now | Encrypted backups, archives, email and file transfers where RSA or elliptic-curve mechanisms protect the data key | Trace how recipients recover the key. Advanced Encryption Standard 256-bit (AES-256) payload encryption alone cannot protect a vulnerable wrapped key. Assess retained copies and test recovery before changing how keys are protected. |
| Start long migrations early | RSA, Elliptic-Curve Digital Signature Algorithm (ECDSA) or Ed25519 signatures in firmware updates, secure boot, code signing, certificate authorities and embedded trust anchors | Identify devices that cannot update their verifier or trust store. Plan signed updates, key rotation and compatibility tests before those devices become difficult to reach. |

Classical public-key algorithms in the last three rows face a future quantum
threat. Their presence alone does not demonstrate a current compromise. Check
actual use before opening a finding. An SSH signing key does not identify the
session key exchange, and a cryptographic name in a scanner rule is not usage.

See [TLS version deprecation](https://www.rfc-editor.org/rfc/rfc8996),
[TLS security recommendations](https://www.rfc-editor.org/rfc/rfc9325),
[signature hash deprecation](https://www.rfc-editor.org/rfc/rfc9155) and
[OpenSSH's explanation of recorded traffic risk](https://www.openssh.com/pq.html).

## Monthly legacy cryptography assessment

Use the approved private register named in workspace instructions, defaulting to
`_code_review/crypto-risk.md` per clone. Review it once per
calendar month and promptly when a new exposure or deprecation is identified.
If the current month has no completed assessment, run it at the next project
session. A copied template carries this rule. Schedule unattended checks separately
for each project that needs them.

1. Check the [priority technologies](#technologies-to-prioritize-now) relevant to
   the project. Inspect changes to code, dependencies, protocols, keys, certificates and signing
   since the last review. Revisit open findings even when the code is unchanged.
   Distinguish deprecated or weak cryptography from future quantum exposure.
2. For each affected component, record evidence, who controls it, the data or
   trust decision at risk, severity and rationale. Consider exposure, data lifetime,
   available mitigations and migration lead time. Label unknowns explicitly.
3. Track the corresponding technical debt separately in the same entry. Record
   a supported replacement or dependency blocker, owner, next action, target date
   and status. For provider-owned gaps, track what the project can verify or change.
   Escalate urgent risks immediately. Close entries only with verification evidence.
4. Append the date, revision, status (`complete` or `pending`), scope, changes in risk, overdue actions and next review
   date. Record a no-findings result when warranted. Preserve history and mark
   incomplete checks pending. Never include key material, credentials or raw captures.
