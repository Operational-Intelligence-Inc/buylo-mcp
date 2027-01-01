INSERT INTO merchant_alias (alias_normalized, merchant_id)
SELECT DISTINCT alias.alias_normalized, m.id
  FROM merchant m
  CROSS JOIN LATERAL (
    VALUES
      (
        trim(
          regexp_replace(
            regexp_replace(split_part(m.domain, '.', 1), '[._-]+', ' ', 'g'),
            '[^a-z0-9 ]+',
            ' ',
            'g'
          )
        )
      ),
      (regexp_replace(split_part(m.domain, '.', 1), '[^a-z0-9]+', '', 'g'))
  ) AS alias(alias_normalized)
 WHERE alias.alias_normalized <> ''
ON CONFLICT DO NOTHING;

UPDATE merchant SET display_name = 'Nike' WHERE domain = 'nike.com';
UPDATE merchant SET display_name = 'Target' WHERE domain = 'target.com';
UPDATE merchant SET display_name = 'Best Buy' WHERE domain = 'bestbuy.com';

INSERT INTO merchant_alias (alias_normalized, merchant_id)
SELECT alias.alias_normalized, m.id
  FROM (
    VALUES
      ('nike', 'nike.com'),
      ('target', 'target.com'),
      ('best buy', 'bestbuy.com'),
      ('bestbuy', 'bestbuy.com')
  ) AS alias(alias_normalized, domain)
  JOIN merchant m ON m.domain = alias.domain
ON CONFLICT DO NOTHING;
