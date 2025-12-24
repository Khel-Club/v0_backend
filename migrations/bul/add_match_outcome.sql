-- 'normal','walkover','forfeit','bye'
ALTER TABLE `match`
  ADD COLUMN `outcome` VARCHAR(32) NOT NULL DEFAULT 'normal',
  ADD COLUMN `outcome_reason` VARCHAR(255) DEFAULT NULL,
  ADD INDEX (`outcome`);