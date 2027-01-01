import type { Metadata } from 'next'
import { CompanyContactBlock, LegalPage, LegalSection } from '@/components/legal/legal-page'
import { GITHUB_URL } from '@/components/landing/github-icon'
import { COMPANY } from '@/lib/company'
import { pageMetadata } from '@/lib/seo'

export const metadata: Metadata = pageMetadata({
  title: 'Terms and Conditions',
  description:
    'The terms that govern your use of the BuyLo coupon MCP server and the GetBuyLo.com website, including how codes are provided and your responsibilities.',
  path: '/terms',
})

const C = COMPANY.legalName

export default function TermsPage() {
  return (
    <LegalPage
      eyebrow="Legal"
      title="Terms and Conditions"
      intro={
        <>
          <p>
            Agreement between User and GetBuyLo.com. The GetBuyLo.com website (the
            &quot;Site&quot;) and the BuyLo MCP server (together, the &quot;Service&quot;) are
            operated by {C} (the &quot;Company&quot;).
          </p>
          <p className="mt-4">
            The Service is offered to you on the condition that you accept these terms, conditions
            and notices (the &quot;Terms&quot;) without modification. Using the Service means you
            agree to all of them. Please read them carefully and keep a copy for your reference.
          </p>
        </>
      }
    >
      <LegalSection title="About the Service">
        <p>
          BuyLo is a Model Context Protocol (MCP) server that gives AI assistants, such as Claude,
          ChatGPT and Cursor, access to promo codes and coupons for online stores. When you ask an
          assistant connected to BuyLo for a discount, it can look up recently seen codes for that
          store. If you later tell your assistant whether a code worked or failed, the assistant
          may report that checkout outcome to BuyLo as aggregate feedback.
        </p>
        <p>
          Coupon codes are created and controlled by the stores that issue them, not by the
          Company. We rank codes mainly by how recently they were seen and how many sources listed
          them. User reports are aggregate feedback and do not currently control ranking. We do not
          check whether codes work, and we do not guarantee that any code is valid, will apply to
          your order, or will produce a particular saving. Stores
          can change or withdraw a code at any time. Prices, discounts and order totals shown on
          the Site are examples.
        </p>
        <p>
          BuyLo does not buy anything, place orders or enter payment details on your behalf. You
          and your AI assistant decide whether to use a code, and every purchase is between you
          and the store. You are responsible for following each store&apos;s terms, including
          their rules on promotions, and the terms of any AI assistant you connect to BuyLo.
        </p>
        <p>
          The Service is currently offered free of charge. If we introduce paid plans, we will
          describe their prices and terms before you are asked to pay. We do not sell physical
          goods.
        </p>
      </LegalSection>

      <LegalSection title="Privacy">
        <p>
          Your use of the Service is subject to the Company&apos;s{' '}
          <a href="/privacy" className="font-semibold underline underline-offset-4">
            Privacy Policy
          </a>
          , which also governs the Site and explains how we collect and use data.
        </p>
      </LegalSection>

      <LegalSection title="Electronic Communications">
        <p>
          Visiting GetBuyLo.com, using the contact form or sending emails to the Company
          constitutes electronic communications. You consent to receive electronic communications,
          and you agree that all agreements, notices, disclosures and other communications we
          provide to you electronically, via email and on the Site, satisfy any legal requirement
          that such communications be in writing.
        </p>
      </LegalSection>

      <LegalSection title="Your Account">
        <p>
          If the Service offers accounts or access keys, you are responsible for keeping them
          confidential, for restricting access to your devices, and for all activity that occurs
          under them. You may not assign or transfer your account or keys to anyone else. The
          Company is not responsible for third-party access that results from theft or
          misappropriation of your account. The Company reserves the right to refuse or cancel
          service, terminate accounts, or remove or edit content in its sole discretion.
        </p>
      </LegalSection>

      <LegalSection title="Children Under Thirteen">
        <p>
          The Company does not knowingly collect, online or offline, personal information from
          persons under the age of thirteen. If you are under 18, you may use the Service only with
          the permission of a parent or guardian.
        </p>
      </LegalSection>

      <LegalSection title="Cancellation/Refund Policy">
        <p>
          You can stop using the Service at any time by removing BuyLo from your AI assistant. The
          Service is currently free, so there is nothing to cancel or refund. If paid plans are
          introduced, payments will be non-refundable, and we will not give refunds or credits for
          partial billing periods or unused features, except where required by law. If you believe
          you were charged in error, contact us at{' '}
          <a href={`mailto:${COMPANY.email}`} className="font-semibold underline underline-offset-4">
            {COMPANY.email}
          </a>{' '}
          within 30 days of the charge and we will review it.
        </p>
      </LegalSection>

      <LegalSection title="Links to Third-Party Sites/Third-Party Services">
        <p>
          The Service may contain or return links to other websites, including store websites
          (&quot;Linked Sites&quot;). Linked Sites are not under the Company&apos;s control, and the
          Company is not responsible for their contents, offers, prices, availability or any
          changes to them. Links are provided only as a convenience, and including a link or a code
          does not imply endorsement of the store or any association with its operators.
        </p>
        <p>
          Some links to stores may be affiliate links, which means the Company may earn a
          commission if you make a purchase. This does not change the price you pay.
        </p>
        <p>
          Certain services made available through the Service are delivered by third-party sites
          and organizations. By using any product, service or functionality originating from the
          GetBuyLo.com domain, you acknowledge and consent that the Company may share information
          and data with any third party with whom it has a contractual relationship to provide the
          requested product, service or functionality on behalf of its users.
        </p>
      </LegalSection>

      <LegalSection title="No Unlawful or Prohibited Use/Intellectual Property">
        <p>
          You are granted a non-exclusive, non-transferable, revocable license to access and use the
          Service strictly in accordance with these Terms. As a condition of your use, you warrant to
          the Company that you will not use the Service for any purpose that is unlawful or
          prohibited by these Terms. You may not use the Service in any manner that could damage,
          disable, overburden or impair it, or interfere with anyone else&apos;s use of it. You may
          not obtain or attempt to obtain any materials or information through any means not
          intentionally made available through the Service.
        </p>
        <p>
          You agree not to scrape, bulk-download, resell or redistribute the coupon data provided by
          the Service, and not to use the Service to build a competing coupon database.
        </p>
        <p>
          All content included as part of the Service, such as text, graphics, logos, images and
          coupon rankings, as well as their compilation and any software used on the Site, is the
          property of the Company or its suppliers and is protected by copyright and other laws that
          protect intellectual property and proprietary rights. You agree to observe all copyright
          and other proprietary notices, legends or other restrictions contained in such content.
          Store names and trademarks belong to their respective owners.
        </p>
        <p>
          You will not modify, publish, transmit, reverse engineer, participate in the transfer or
          sale of, create derivative works from, or in any way exploit any of the content, in whole
          or in part, found on the Service. You agree that you do not acquire any ownership rights in
          any protected content. We do not grant you any licenses, express or implied, to the
          intellectual property of the Company or our licensors except as expressly authorized by
          these Terms.
        </p>
        <p>
          Nothing in these Terms limits your rights under an open source license. The source code
          in the{' '}
          <a href={GITHUB_URL} className="font-semibold underline underline-offset-4">
            BuyLo GitHub repository
          </a>{' '}
          is available under the MIT License, which lets you use, copy, modify and distribute it.
          That license does not cover the coupon data provided by the Service, the BuyLo name and
          logo, or our blog posts and author photos.
        </p>
      </LegalSection>

      <LegalSection title="Materials Provided to the Company">
        <p>
          The Company does not claim ownership of the materials you provide to the Service,
          including feedback, suggestions and messages sent through the contact form (collectively,
          &quot;Submissions&quot;). However, by providing a
          Submission, you grant the Company, its affiliated companies and necessary sublicensees
          permission to use it in connection with the operation of their businesses, including the
          rights to copy, distribute, transmit, publicly display, reproduce, edit, translate and
          reformat it.
        </p>
        <p>
          No compensation will be paid for the use of your Submission. The Company is under no
          obligation to use any Submission and may remove any Submission at any time in its sole
          discretion. By providing a Submission, you warrant that you own or otherwise control all
          the rights needed to provide it.
        </p>
      </LegalSection>

      <LegalSection title="International Users">
        <p>
          The Service is controlled, operated and administered by the Company from our offices
          within the USA. If you access the Service from a location outside the USA, you are
          responsible for compliance with all local laws. You agree that you will not use the
          Company&apos;s content in any country or in any manner prohibited by any applicable laws,
          restrictions or regulations.
        </p>
      </LegalSection>

      <LegalSection title="Indemnification">
        <p>
          You agree to indemnify, defend and hold harmless the Company, its officers, directors,
          employees, agents and third parties, for any losses, costs, liabilities and expenses
          (including reasonable attorneys&apos; fees) relating to or arising out of your use of or
          inability to use the Service, your violation of any terms of this Agreement, your
          violation of any rights of a third party, or your violation of any applicable laws, rules
          or regulations. The Company reserves the right, at its own cost, to assume the exclusive
          defense and control of any matter otherwise subject to indemnification by you, in which
          event you will fully cooperate with the Company in asserting any available defenses.
        </p>
      </LegalSection>

      <LegalSection title="Arbitration">
        <p>
          If the parties are not able to resolve any dispute between them arising out of or
          concerning these Terms, or any provisions hereof, whether in contract, tort or otherwise
          at law or in equity for damages or any other relief, then such dispute shall be resolved
          only by final and binding arbitration pursuant to the Federal Arbitration Act, conducted
          by a single neutral arbitrator and administered by the American Arbitration Association,
          or a similar arbitration service selected by the parties, in a location mutually agreed
          upon by the parties. The arbitrator&apos;s award shall be final, and judgment may be
          entered upon it in any court having jurisdiction. If any legal or equitable action,
          proceeding or arbitration arises out of or concerns these Terms, the prevailing party
          shall be entitled to recover its costs and reasonable attorneys&apos; fees.
        </p>
        <p>
          The parties agree to arbitrate all disputes and claims regarding these Terms, or arising
          as a result of these Terms, whether directly or indirectly, including tort claims. The
          parties agree that the Federal Arbitration Act governs the interpretation and enforcement
          of this provision. The entire dispute, including the scope and enforceability of this
          arbitration provision, shall be determined by the arbitrator. This provision shall
          survive the termination of these Terms.
        </p>
      </LegalSection>

      <LegalSection title="Class Action Waiver">
        <p>
          Any arbitration under these Terms will take place on an individual basis; class
          arbitrations and class, representative or collective actions are not permitted. THE
          PARTIES AGREE THAT A PARTY MAY BRING CLAIMS AGAINST THE OTHER ONLY IN EACH&apos;S
          INDIVIDUAL CAPACITY, AND NOT AS A PLAINTIFF OR CLASS MEMBER IN ANY PUTATIVE CLASS,
          COLLECTIVE AND/OR REPRESENTATIVE PROCEEDING, SUCH AS IN THE FORM OF A PRIVATE ATTORNEY
          GENERAL ACTION AGAINST THE OTHER. Further, unless both you and the Company agree
          otherwise, the arbitrator may not consolidate more than one person&apos;s claims, and may
          not otherwise preside over any form of a representative or class proceeding.
        </p>
      </LegalSection>

      <LegalSection title="Liability Disclaimer">
        <p>
          THE INFORMATION, SOFTWARE, PRODUCTS, COUPON CODES AND SERVICES INCLUDED IN OR AVAILABLE
          THROUGH THE SERVICE MAY INCLUDE INACCURACIES, EXPIRED CODES OR TYPOGRAPHICAL ERRORS.
          CHANGES ARE PERIODICALLY ADDED TO THE INFORMATION HEREIN. THE COMPANY AND/OR ITS
          SUPPLIERS MAY MAKE IMPROVEMENTS AND/OR CHANGES TO THE SERVICE AT ANY TIME.
        </p>
        <p>
          THE COMPANY AND/OR ITS SUPPLIERS MAKE NO REPRESENTATIONS ABOUT THE SUITABILITY,
          RELIABILITY, AVAILABILITY, TIMELINESS AND ACCURACY OF THE INFORMATION, SOFTWARE,
          PRODUCTS, COUPON CODES, SERVICES AND RELATED GRAPHICS CONTAINED IN THE SERVICE FOR ANY
          PURPOSE. TO THE MAXIMUM EXTENT PERMITTED BY APPLICABLE LAW, ALL SUCH INFORMATION,
          SOFTWARE, PRODUCTS, COUPON CODES, SERVICES AND RELATED GRAPHICS ARE PROVIDED &quot;AS
          IS&quot; WITHOUT WARRANTY OR CONDITION OF ANY KIND. THE COMPANY AND/OR ITS SUPPLIERS
          HEREBY DISCLAIM ALL WARRANTIES AND CONDITIONS WITH REGARD TO THEM, INCLUDING ALL IMPLIED
          WARRANTIES OR CONDITIONS OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE, TITLE AND
          NON-INFRINGEMENT.
        </p>
        <p>
          TO THE MAXIMUM EXTENT PERMITTED BY APPLICABLE LAW, IN NO EVENT SHALL THE COMPANY AND/OR
          ITS SUPPLIERS BE LIABLE FOR ANY DIRECT, INDIRECT, PUNITIVE, INCIDENTAL, SPECIAL OR
          CONSEQUENTIAL DAMAGES OR ANY DAMAGES WHATSOEVER INCLUDING, WITHOUT LIMITATION, DAMAGES
          FOR LOSS OF USE, DATA OR PROFITS, OR FOR ANY PRICE PAID OR SAVING NOT RECEIVED, ARISING
          OUT OF OR IN ANY WAY CONNECTED WITH THE USE OR PERFORMANCE OF THE SERVICE, WITH THE DELAY
          OR INABILITY TO USE THE SERVICE, THE PROVISION OF OR FAILURE TO PROVIDE SERVICES, OR FOR
          ANY INFORMATION, SOFTWARE, PRODUCTS, COUPON CODES, SERVICES AND RELATED GRAPHICS
          OBTAINED THROUGH THE SERVICE, OR OTHERWISE ARISING OUT OF THE USE OF THE SERVICE,
          WHETHER BASED ON CONTRACT, TORT, NEGLIGENCE, STRICT LIABILITY OR OTHERWISE, EVEN IF THE
          COMPANY OR ANY OF ITS SUPPLIERS HAS BEEN ADVISED OF THE POSSIBILITY OF DAMAGES. BECAUSE
          SOME STATES/JURISDICTIONS DO NOT ALLOW THE EXCLUSION OR LIMITATION OF LIABILITY FOR
          CONSEQUENTIAL OR INCIDENTAL DAMAGES, THE ABOVE LIMITATION MAY NOT APPLY TO YOU. IF YOU
          ARE DISSATISFIED WITH ANY PORTION OF THE SERVICE, OR WITH ANY OF THESE TERMS OF USE, YOUR
          SOLE AND EXCLUSIVE REMEDY IS TO DISCONTINUE USING THE SERVICE.
        </p>
      </LegalSection>

      <LegalSection title="Termination/Access Restriction">
        <p>
          The Company reserves the right, in its sole discretion, to terminate your access to the
          Service or any portion of it at any time, without notice. To the maximum extent permitted
          by law, this agreement is governed by the laws of the State of New York, and you consent
          to the exclusive jurisdiction and venue of courts in New York in all disputes arising out
          of or relating to the use of the Service. Use of the Service is unauthorized in any
          jurisdiction that does not give effect to all provisions of these Terms, including,
          without limitation, this section.
        </p>
        <p>
          You agree that no joint venture, partnership, employment or agency relationship exists
          between you and the Company as a result of this agreement or use of the Service. The
          Company&apos;s performance of this agreement is subject to existing laws and legal
          process, and nothing in this agreement limits the Company&apos;s right to comply with
          governmental, court and law enforcement requests or requirements relating to your use of
          the Service. If any part of this agreement is determined to be invalid or unenforceable
          under applicable law, including the warranty disclaimers and liability limitations above,
          the invalid or unenforceable provision will be deemed superseded by a valid, enforceable
          provision that most closely matches the intent of the original, and the remainder of the
          agreement shall continue in effect.
        </p>
        <p>
          Unless otherwise specified herein, this agreement constitutes the entire agreement
          between you and the Company with respect to the Service, and it supersedes all prior or
          contemporaneous communications and proposals, whether electronic, oral or written. A
          printed version of this agreement and of any notice given in electronic form shall be
          admissible in judicial or administrative proceedings to the same extent and subject to
          the same conditions as other business documents and records originally generated and
          maintained in printed form. It is the express wish of the parties that this agreement and
          all related documents be written in English.
        </p>
      </LegalSection>

      <LegalSection title="Changes to Terms">
        <p>
          The Company reserves the right, in its sole discretion, to change the Terms under which
          the Service is offered. The most current version of the Terms will supersede all previous
          versions. We encourage you to review the Terms periodically to stay informed of updates.
        </p>
      </LegalSection>

      <LegalSection title="Contact Us">
        <p>
          The Company welcomes your questions or comments regarding the Terms. You can also reach
          us through the{' '}
          <a href="/contact" className="font-semibold underline underline-offset-4">
            contact form
          </a>
          .
        </p>
        <CompanyContactBlock />
      </LegalSection>
    </LegalPage>
  )
}
