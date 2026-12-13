package com.example.furnarms.item;

import com.example.furnarms.FurnArms;
import net.minecraft.client.util.ITooltipFlag;
import net.minecraft.entity.Entity;
import net.minecraft.entity.EntityLivingBase;
import net.minecraft.entity.player.EntityPlayer;
import net.minecraft.init.SoundEvents;
import net.minecraft.item.EnumAction;
import net.minecraft.item.Item;
import net.minecraft.item.ItemStack;
import net.minecraft.nbt.NBTTagCompound;
import net.minecraft.util.ActionResult;
import net.minecraft.util.DamageSource;
import net.minecraft.util.EnumActionResult;
import net.minecraft.util.EnumHand;
import net.minecraft.util.EnumParticleTypes;
import net.minecraft.util.SoundCategory;
import net.minecraft.util.SoundEvent;
import net.minecraft.util.math.AxisAlignedBB;
import net.minecraft.util.math.RayTraceResult;
import net.minecraft.util.math.Vec3d;
import net.minecraft.util.text.TextComponentString;
import net.minecraft.world.World;
import net.minecraft.world.WorldServer;
import net.minecraftforge.fml.relauncher.Side;
import net.minecraftforge.fml.relauncher.SideOnly;

import javax.annotation.Nullable;
import java.util.List;
import java.util.Random;

/**
 * Универсальное огнестрельное оружие (hitscan).
 * Все характеристики задаются в конструкторе — так легко добавлять новые стволы.
 */
public class ItemGun extends Item {
    private final double damage;
    private final int fireDelay;     // тиков между выстрелами (20 тиков = 1 сек)
    private final int magSize;
    private final int reloadTicks;
    private final float spread;
    private final int range;
    private final boolean auto;
    private final boolean scoped;    // зум при Shift (снайперка)
    private final Item ammoItem;
    private final SoundEvent sound;
    private final float volume, pitch;

    public ItemGun(String name, double damage, int fireDelay, int magSize, int reloadTicks, float spread,
                   int range, boolean auto, boolean scoped, Item ammoItem,
                   SoundEvent sound, float volume, float pitch) {
        this.damage = damage;
        this.fireDelay = fireDelay;
        this.magSize = magSize;
        this.reloadTicks = reloadTicks;
        this.spread = spread;
        this.range = range;
        this.auto = auto;
        this.scoped = scoped;
        this.ammoItem = ammoItem;
        this.sound = sound;
        this.volume = volume;
        this.pitch = pitch;
        setRegistryName(FurnArms.MODID, name);
        setUnlocalizedName(FurnArms.MODID + "." + name);
        setCreativeTab(FurnArms.TAB);
        setMaxStackSize(1);
    }

    public boolean isScoped() { return scoped; }

    // ---------- патроны в магазине (NBT) ----------
    public static int getAmmo(ItemStack s) {
        return s.hasTagCompound() ? s.getTagCompound().getInteger("Ammo") : 0;
    }

    public static void setAmmo(ItemStack s, int n) {
        if (!s.hasTagCompound()) s.setTagCompound(new NBTTagCompound());
        s.getTagCompound().setInteger("Ammo", n);
    }

    // ---------- использование ----------
    @Override public int getMaxItemUseDuration(ItemStack s) { return 72000; }
    @Override public EnumAction getItemUseAction(ItemStack s) { return EnumAction.NONE; }

    @Override
    public ActionResult<ItemStack> onItemRightClick(World world, EntityPlayer player, EnumHand hand) {
        ItemStack gun = player.getHeldItem(hand);
        if (getAmmo(gun) <= 0 || (!scoped && player.isSneaking())) {
            reload(world, player, gun);
            return new ActionResult<>(EnumActionResult.SUCCESS, gun);
        }
        shoot(world, player, gun);
        if (auto) {
            player.setActiveHand(hand);
        } else {
            player.getCooldownTracker().setCooldown(this, fireDelay);
        }
        return new ActionResult<>(EnumActionResult.SUCCESS, gun);
    }

    /** Автоогонь: пока зажата ПКМ. */
    @Override
    public void onUsingTick(ItemStack stack, EntityLivingBase living, int count) {
        if (!auto || !(living instanceof EntityPlayer) || living.world.isRemote) return;
        int elapsed = getMaxItemUseDuration(stack) - count;
        if (elapsed <= 0 || elapsed % fireDelay != 0) return;
        EntityPlayer p = (EntityPlayer) living;
        if (getAmmo(stack) <= 0) {
            p.stopActiveHand();
            return;
        }
        shoot(p.world, p, stack);
    }

    // не прерываем автоогонь, когда меняется NBT (кол-во патронов)
    public boolean canContinueUsing(ItemStack oldStack, ItemStack newStack) {
        return oldStack.getItem() == newStack.getItem();
    }

    @Override
    public boolean shouldCauseReequipAnimation(ItemStack oldStack, ItemStack newStack, boolean slotChanged) {
        return slotChanged || oldStack.getItem() != newStack.getItem();
    }

    // ---------- перезарядка ----------
    private void reload(World world, EntityPlayer p, ItemStack gun) {
        if (world.isRemote) return;
        int cur = getAmmo(gun);
        int need = magSize - cur;
        if (need <= 0) return;

        int found = 0;
        if (p.capabilities.isCreativeMode) {
            found = need;
        } else {
            for (int i = 0; i < p.inventory.getSizeInventory() && found < need; i++) {
                ItemStack s = p.inventory.getStackInSlot(i);
                if (s.getItem() == ammoItem) {
                    int take = Math.min(need - found, s.getCount());
                    s.shrink(take);
                    found += take;
                }
            }
        }
        if (found <= 0) {
            p.sendStatusMessage(new TextComponentString("Нет патронов"), true);
            return;
        }
        setAmmo(gun, cur + found);
        p.getCooldownTracker().setCooldown(this, reloadTicks);
        world.playSound(null, p.posX, p.posY, p.posZ, SoundEvents.BLOCK_IRON_TRAPDOOR_CLOSE,
                SoundCategory.PLAYERS, 1.0F, 1.3F);
    }

    // ---------- выстрел ----------
    private void shoot(World world, EntityPlayer p, ItemStack gun) {
        if (world.isRemote) return;
        setAmmo(gun, getAmmo(gun) - 1);

        float factor = p.isSneaking() ? (scoped ? 0.05F : 0.6F) : 1.0F;
        float s = spread * factor;
        Random rnd = p.getRNG();

        Vec3d eye = p.getPositionEyes(1.0F);
        Vec3d look = p.getLookVec();
        look = new Vec3d(look.x + rnd.nextGaussian() * s,
                         look.y + rnd.nextGaussian() * s,
                         look.z + rnd.nextGaussian() * s).normalize();
        Vec3d end = eye.add(look.x * range, look.y * range, look.z * range);

        RayTraceResult blockHit = world.rayTraceBlocks(eye, end, false, true, false);
        if (blockHit != null) end = blockHit.hitVec;

        Entity target = null;
        Vec3d targetPos = null;
        double best = eye.squareDistanceTo(end);

        AxisAlignedBB area = p.getEntityBoundingBox()
                .expand(look.x * range, look.y * range, look.z * range).grow(1.0D);
        List<Entity> list = world.getEntitiesWithinAABBExcludingEntity(p, area);
        for (Entity e : list) {
            if (!e.canBeCollidedWith()) continue;
            AxisAlignedBB bb = e.getEntityBoundingBox().grow(e.getCollisionBorderSize() + 0.05D);
            RayTraceResult r = bb.calculateIntercept(eye, end);
            if (r != null) {
                double d = eye.squareDistanceTo(r.hitVec);
                if (d < best) {
                    best = d;
                    target = e;
                    targetPos = r.hitVec;
                }
            }
        }

        if (target != null) {
            float dmg = (float) damage;
            // падение урона с расстоянием
            dmg *= 1.0F - 0.5F * (float) (Math.sqrt(best) / range);
            boolean head = target instanceof EntityLivingBase
                    && targetPos.y > target.posY + target.getEyeHeight() - 0.2D;
            if (head) {
                dmg *= 2.0F;
                p.sendStatusMessage(new TextComponentString("Хедшот!"), true);
            }
            target.hurtResistantTime = 0;
            target.attackEntityFrom(DamageSource.causePlayerDamage(p), dmg);
            world.playSound(null, p.posX, p.posY, p.posZ, SoundEvents.ENTITY_ARROW_HIT_PLAYER,
                    SoundCategory.PLAYERS, 0.4F, head ? 1.8F : 1.3F);
        }

        // трассер
        if (world instanceof WorldServer) {
            WorldServer ws = (WorldServer) world;
            double len = Math.sqrt(best);
            for (double d = 2.0D; d < len; d += 1.5D) {
                ws.spawnParticle(EnumParticleTypes.CRIT, eye.x + look.x * d, eye.y + look.y * d,
                        eye.z + look.z * d, 1, 0, 0, 0, 0.0D);
            }
            Vec3d muzzle = eye.add(look.x * 1.0D, look.y * 1.0D - 0.1D, look.z * 1.0D);
            ws.spawnParticle(EnumParticleTypes.SMOKE_NORMAL, muzzle.x, muzzle.y, muzzle.z, 2, 0.02, 0.02, 0.02, 0.0D);
        }

        world.playSound(null, p.posX, p.posY, p.posZ, sound, SoundCategory.PLAYERS, volume, pitch);
    }

    // ---------- индикатор патронов ----------
    @Override public boolean showDurabilityBar(ItemStack stack) { return true; }

    @Override
    public double getDurabilityForDisplay(ItemStack stack) {
        return 1.0D - (double) getAmmo(stack) / (double) magSize;
    }

    @SideOnly(Side.CLIENT)
    @Override
    public void addInformation(ItemStack stack, @Nullable World world, List<String> tooltip, ITooltipFlag flag) {
        tooltip.add("Патроны: " + getAmmo(stack) + " / " + magSize);
        tooltip.add("Урон: " + damage + (auto ? "  (авто)" : "  (одиночный)"));
        tooltip.add(scoped ? "Shift — прицел" : "Shift + ПКМ — перезарядка");
    }
}
