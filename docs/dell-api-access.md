# Dell TechDirect as-shipped configuration API: access request

## What we have verified

- Dell's TechDirect API guidance says the service uses HTTPS, OAuth and JSON, and that customers enroll/manage API access in the TechDirect dashboard.
- Dell's public API catalog currently exposes a TechDirect PC Management API, but does not publicly document a Service Tag as-shipped configuration endpoint.
- Dell procurement integration material describes a TechDirect Services API as providing warranty entitlement/expiry data and as-shipped configuration information. The material does not give a current public endpoint, schema or onboarding contract.

This is enough to justify asking Dell for the capability, but not enough to implement an API client safely. In particular, do not assume the public Warranty Management API returns original factory parts.

## Request to Dell account team / TechDirect integration team

**Subject:** Request for TechDirect API access – Service Tag original as-shipped configuration

We are developing an internal Dell server inventory utility that needs to retrieve the original factory-shipped configuration for Dell PowerEdge servers using their Service Tags.

Could you please confirm whether our organization/account is eligible for the Dell TechDirect Services API or another supported API/data feed that provides **as-shipped/original configuration** details?

Our required response fields are:
- Service Tag and system model;
- Dell SKU number and SKU description;
- Dell part number;
- part description;
- shipped quantity;
- preferably the original response/payload for audit purposes.

Please provide or confirm:

1. The exact API/product name and whether it is currently supported for our account and India region.
2. The current API documentation or SDK, including version and sample request/response.
3. The API endpoint and lookup operation for one Service Tag, and whether bulk lookups are supported.
4. OAuth authentication details: grant type, token URL, scopes/audience, and the process to request client credentials.
5. Required TechDirect enrollment, account roles, approvals and any commercial prerequisites.
6. Rate limits, pagination, availability/SLA and support contact.
7. Whether the response includes individual Dell part numbers and quantities (not only high-level product or warranty data).

We are not looking for current installed-hardware discovery through iDRAC/Redfish. The requirement is specifically the **original configuration as shipped by Dell**.

Please route this request to the TechDirect API / Services API integration team if needed.

Regards,
[Name]
[Company]
[Customer/account number, if appropriate]
