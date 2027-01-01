import type { Metadata } from 'next'
import { CompanyContactBlock, LegalPage, LegalSection } from '@/components/legal/legal-page'
import { pageMetadata } from '@/lib/seo'

export const metadata: Metadata = pageMetadata({
  title: 'Privacy Policy',
  description:
    'How BuyLo and GetBuyLo.com collect, use and protect your information, including what the MCP server receives when your AI assistant looks up codes.',
  path: '/privacy',
})

function List({ items }: { items: string[] }) {
  return (
    <ul className="flex list-disc flex-col gap-2 pl-5 marker:text-primary">
      {items.map((item) => (
        <li key={item}>{item}</li>
      ))}
    </ul>
  )
}

export default function PrivacyPage() {
  return (
    <LegalPage
      eyebrow="Legal"
      title="Privacy Policy"
      intro={
        <>
          <p>
            This Privacy Policy (&quot;Policy&quot;) applies to GetBuyLo.com and the BuyLo MCP
            server, operated by Operational Intelligence Inc. (&quot;Company&quot;), and governs
            data collection and usage. Unless otherwise noted, all references to the Company include
            the website and the Service.
          </p>
          <p className="mt-4">
            BuyLo is built to see as little as possible. It only learns about the store your AI
            assistant asks it about. It never reads your browser tabs, cart or browsing history. By
            using the Service, you consent to the data practices described in this Policy.
          </p>
        </>
      }
    >
      <LegalSection title="I. Collection of Your Personal Information">
        <p>
          When you use the contact form or email us, we collect:
        </p>
        <List items={['Your name', 'Your email address', 'The content of your message']} />
        <p>
          When an AI assistant or other MCP client asks the BuyLo MCP server for codes, we store
          the time, the store it asked about, the product category and country if it sent them,
          which store we matched and how many codes we returned. We store these records without
          your name, email address or IP address.
        </p>
        <p>
          If your AI assistant reports whether a specific code worked or failed after you tried it,
          we store only a daily aggregate count for that known code and store. We do not store order
          details, prices, cart contents, account information or free-form checkout notes.
        </p>
        <p>
          Separately, server logs record the IP address and user agent each request came from, the
          time and the page or address requested. Our hosting provider currently keeps these logs
          for up to 30 days.
        </p>
        <p>
          BuyLo does not ask for your conversation with the assistant, your cart contents, prices
          you paid or your payment details. Your assistant decides what to send, and we store the
          store name or website as it was sent, after removing unusual characters.
        </p>
        <p>
          If we introduce accounts or paid plans in the future, we may collect additional
          information, such as billing details, to provide them. We will update this Policy before
          we do.
        </p>
      </LegalSection>

      <LegalSection title="II. Use of Your Personal Information">
        <p>The Company collects and uses your personal information in the following ways:</p>
        <List
          items={[
            'To operate and deliver the Service, including returning coupon codes to your AI assistant.',
            'To respond to messages you send us and provide support.',
            'To notify you about changes to our website or the Service.',
            'To secure the Service: preventing abuse, fraud and automated scraping, and keeping security logs.',
            'To understand how the website and the Service are used and to improve them, using the analytics described in Section III.',
            'To comply with legal obligations, applicable laws, regulations, legal processes or governmental requests; to enforce our terms; and to maintain internal records.',
            'For any other purpose with your consent.',
          ]}
        />
        <p>
          The Company may also use your personally identifiable information to inform you of other
          products or services available from the Company and its affiliates.
        </p>
      </LegalSection>

      <LegalSection title="III. Sharing Information with Third Parties">
        <p>The Company does not sell, rent or lease its customer lists to third parties.</p>
        <p>The Company does not sell biometric data to third parties.</p>
        <p>
          The Company uses the following service providers. Railway hosts this website and the
          Service. Resend delivers messages sent through our contact form to us; it processes your
          name, email address and message to do so.
        </p>
        <p>
          On this website we use Google Analytics, through Google Tag Manager, to measure visits and
          how pages are used. Google Tag Manager is loaded through our own domain using Google tag
          gateway. Google Analytics may set cookies or similar identifiers in your browser and
          receive your IP address, approximate location, device and browser information, and the
          pages you view.
        </p>
        <p>
          When you follow a link from BuyLo to a store, the store receives information about your
          visit according to its own privacy policy. If that link is an affiliate link, the
          affiliate network may also learn that the visit came from BuyLo.
        </p>
        <p>
          The Company may share data with trusted partners to help perform statistical analysis,
          send you email or provide customer support. All such third parties are prohibited from
          using your personal information except to provide these services to the Company, and they
          are required to keep it confidential. The Company may disclose your personal
          information, without notice, if required to do so by law or in the good-faith belief that
          such action is necessary to: (a) conform to the requirements of the law or comply with
          legal process served on the Company; (b) protect and defend the rights or property of the
          Company; and/or (c) act under exigent circumstances to protect the personal safety of
          users of the Company or the public.
        </p>
      </LegalSection>

      <LegalSection title="IV. Your Privacy Choices">
        <p>
          Under the California Consumer Privacy Act of 2018 (CCPA) and certain other privacy and
          data protection laws, as applicable, you may have the right to know what personal
          information we collect, use and disclose; to request access to or deletion of your
          personal information; and to opt out of the sale or sharing of your personal information.
        </p>
        <p>
          The Company does not sell your personal information in exchange for money. Because
          analytics providers may collect identifiers and browsing activity through cookies on our
          website, some laws may treat this as &quot;sharing&quot; of personal information. Where
          applicable, you may opt out by contacting us using the details at the end of this Policy.
          You can also block or delete cookies in your browser settings.
        </p>
        <p>To exercise any applicable right, contact us using the details at the end of this Policy.</p>
      </LegalSection>

      <LegalSection title="V. Tracking User Behavior">
        <p>
          The Company may keep track of the pages our users visit within the website, and which
          stores are most often requested through the Service, to determine which features and
          stores are most popular. We may also review aggregate worked/failed coupon reports. This
          data is used to improve the Service, for example by adding codes for stores people ask
          about.
        </p>
      </LegalSection>

      <LegalSection title="VI. Automatically Collected Information">
        <p>
          The Company may automatically collect information about your computer hardware and
          software. This can include your IP address, browser type, domain names, access times and
          referring website addresses. This information is used to operate the Service, to maintain
          its quality and security, and to provide general statistics about its use.
        </p>
      </LegalSection>

      <LegalSection title="VII. Use of Cookies">
        <p>
          The website may use &quot;cookies&quot; to help measure and improve your experience. A
          cookie is a text file placed on your device by a web page server. Cookies cannot be used
          to run programs or deliver viruses to your computer. They are uniquely assigned to you and
          can only be read by a web server in the domain that issued them.
        </p>
        <p>
          The BuyLo MCP server does not set cookies in your browser. Our analytics provider may use
          cookies on the website as described in Section III.
        </p>
        <p>
          You can accept or decline cookies. Most web browsers accept cookies automatically, but you
          can usually change your browser settings to decline them. If you decline cookies, some
          features of the website may not work as expected.
        </p>
      </LegalSection>

      <LegalSection title="VIII. Links">
        <p>
          This website and the Service contain links to other sites, including store websites.
          Please be aware that we are not responsible for the content or privacy practices of other
          sites. We encourage you to be aware when you leave our site and to read the privacy
          statements of any other site that collects personally identifiable information.
        </p>
      </LegalSection>

      <LegalSection title="IX. Security of Your Personal Information">
        <p>
          The Company secures your personal information from unauthorized access, use or
          disclosure. The Company uses the following methods for this purpose:
        </p>
        <List
          items={[
            'SSL/TLS encryption for all traffic to the website and the MCP server',
            'Storing coupon results separately from contact details',
            'Limiting access to personal information to people who need it to run the Service',
          ]}
        />
        <p>
          We strive to take appropriate security measures to protect against unauthorized access to
          or alteration of your personal information. Unfortunately, no data transmission over the
          Internet or any wireless network can be guaranteed to be 100 percent secure. As a result,
          while we strive to protect your personal information, you acknowledge that: (a) there are
          security and privacy limitations inherent to the Internet that are beyond our control; and
          (b) the security, integrity and privacy of any and all information and data exchanged
          between you and us through this site cannot be guaranteed.
        </p>
      </LegalSection>

      <LegalSection title="X. Right to Deletion">
        <p>
          Subject to certain exceptions set out below, on receipt of a verifiable request from you,
          we will delete your personal information from our records and direct any service
          providers to delete your personal information from their records.
        </p>
        <p>
          Please note that we may not be able to comply with requests to delete your personal
          information if it is necessary to:
        </p>
        <List
          items={[
            'Complete the transaction for which the personal information was collected, provide a service requested by you or reasonably anticipated within the context of our ongoing relationship with you, or otherwise perform a contract between you and us;',
            'Detect security incidents, protect against malicious, deceptive, fraudulent or illegal activity, or prosecute those responsible for that activity;',
            'Debug to identify and repair errors that impair existing intended functionality;',
            'Exercise free speech, ensure the right of another consumer to exercise their right of free speech, or exercise another right provided for by law;',
            'Comply with the California Electronic Communications Privacy Act;',
            'Engage in public or peer-reviewed scientific, historical or statistical research in the public interest that adheres to all other applicable ethics and privacy laws, when our deletion of the information is likely to render impossible or seriously impair the achievement of such research, provided we have obtained your informed consent;',
            'Enable solely internal uses that are reasonably aligned with your expectations based on your relationship with us;',
            'Comply with an existing legal obligation; or',
            'Otherwise use your personal information internally in a lawful manner that is compatible with the context in which you provided the information.',
          ]}
        />
      </LegalSection>

      <LegalSection title="XI. Data Security and Breach Notification">
        <p>
          The Company maintains reasonable administrative, technical and physical safeguards
          designed to protect personal information from unauthorized access, acquisition,
          disclosure or use. In the event of a security incident involving personal information,
          the Company will promptly investigate and provide notice to affected individuals and,
          where required, to applicable regulatory authorities, in the manner and within the
          timeframes prescribed by applicable law.
        </p>
      </LegalSection>

      <LegalSection title="XII. Children Under 13">
        <p>
          The Company does not knowingly collect personally identifiable information from children
          under the age of thirteen. If you are under 18, you may use the Service only with the
          permission of a parent or guardian.
        </p>
      </LegalSection>

      <LegalSection title="XIII. Email Communications">
        <p>
          If you contact us, we will reply by email from our own mailbox. We do not add you to a
          marketing list because you used the contact form. Messages sent through the contact form
          are delivered to us by Resend, which processes your name, email address and message only
          on the Company&apos;s instructions.
        </p>
        <p>
          If we send you marketing or promotional email in the future, you will be able to opt out
          by clicking the unsubscribe link in any such email.
        </p>
      </LegalSection>

      <LegalSection title="XIV. External Data Storage Sites">
        <p>
          We may store your data on servers provided by third-party hosting vendors with whom we
          have contracted.
        </p>
      </LegalSection>

      <LegalSection title="XV. Changes to This Statement">
        <p>
          The Company reserves the right to change this Policy from time to time, for example, when
          there are changes in our services, our data protection practices or the law. When changes
          to this Policy are significant, we will inform you with a prominent notice on our website
          and/or an update to our privacy information. Your continued use of the website and/or the
          Service after such modifications will constitute your: (a) acknowledgment of the
          modified Policy; and (b) agreement to abide and be bound by it.
        </p>
      </LegalSection>

      <LegalSection title="XVI. Contact Information">
        <p>
          The Company welcomes your questions or comments regarding this Policy. If you believe that
          the Company has not adhered to this Policy, please contact the Company at:
        </p>
        <CompanyContactBlock />
      </LegalSection>
    </LegalPage>
  )
}
